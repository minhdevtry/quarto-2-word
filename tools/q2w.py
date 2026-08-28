#!/usr/bin/env python3
"""
tools/q2w.py - CLI helper hỗ trợ scaffold tài liệu từ mẫu vàng và build 1 lệnh
cho hệ thống Quarto to Word (quarto-2-word).

Cung cấp các lệnh:
  - q2w list-goldens: Liệt kê các mẫu vàng hiện có trong goldens/registry.md
  - q2w init <golden_id> <target_dir> [doc_title]: Nhân bản mẫu vàng sang tài liệu mới
  - q2w build <target_qmd>: Render Quarto và tự động kích hoạt script polish OpenXML
  - q2w diff <target_qmd> <template_docx>: Gọi vòng lặp so sánh trực quan thị giác
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
REGISTRY_PATH = REPO_ROOT / "goldens" / "registry.md"

# Python interpreter preference
VENV_PYTHON = TOOLS_DIR / ".venv" / "bin" / "python3"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable


def load_registry(registry_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Đọc và trích xuất danh sách các mẫu vàng từ goldens/registry.md."""
    path = registry_path or REGISTRY_PATH
    if not path.exists():
        return []

    content = path.read_text(encoding="utf-8")
    goldens: List[Dict[str, Any]] = []

    # 1. Trích xuất từ bảng tóm tắt "Mục Lục Các Mẫu Vàng"
    table_pattern = re.compile(
        r"\|\s*`?([a-zA-Z0-9_-]+)`?\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*`?([^`|]+)`?\s*\|\s*([^|]+)\|"
    )
    table_entries = {}
    for match in table_pattern.finditer(content):
        gid, name, doc_type, skeleton_dir, build_cmd = [m.strip() for m in match.groups()]
        if gid.lower() in ("mã mẫu", "---", ":---", ":---:"):
            continue
        table_entries[gid] = {
            "name": name,
            "doc_type": doc_type,
            "source_dir": skeleton_dir.rstrip("/"),
            "build_cmd": build_cmd,
        }

    # 2. Trích xuất chi tiết từng Section mẫu vàng (## 1. Mẫu Vàng: ...)
    section_pattern = re.compile(
        r"##\s+\d+\.\s+Mẫu Vàng:\s+`?([a-zA-Z0-9_-]+)`?(.*?)(?=(?:\n##\s+\d+|\Z))",
        re.DOTALL,
    )
    for section_match in section_pattern.finditer(content):
        gid = section_match.group(1).strip()
        sec_text = section_match.group(2)

        # Trích xuất các trường thông tin
        id_match = re.search(r"-\s*\*\*Mã định danh\*\*:\s*`?([a-zA-Z0-9_-]+)`?", sec_text)
        golden_id = id_match.group(1).strip() if id_match else gid

        doc_type_match = re.search(r"-\s*\*\*Loại văn bản áp dụng\*\*:\s*(.+)", sec_text)
        doc_type = doc_type_match.group(1).strip() if doc_type_match else table_entries.get(golden_id, {}).get("doc_type", "")

        dir_match = re.search(r"-\s*\*\*Thư mục gốc\*\*:\s*`?([^`\n\r]+)`?", sec_text)
        source_dir = dir_match.group(1).strip().rstrip("/") if dir_match else table_entries.get(golden_id, {}).get("source_dir", "")

        qmd_match = re.search(r"-\s*\*\*File QMD mẫu\*\*:\s*`?([^`\n\r]+)`?", sec_text)
        qmd_template = qmd_match.group(1).strip() if qmd_match else ""

        ref_match = re.search(r"-\s*\*\*Reference Doc\*\*:\s*`?([^`\n\r]+)`?", sec_text)
        reference_doc = ref_match.group(1).strip() if ref_match else ""

        polish_match = re.search(r"-\s*\*\*Script Polish OpenXML\*\*:\s*`?([^`\n\r]+)`?", sec_text)
        polish_script = polish_match.group(1).strip() if polish_match else ""

        media_match = re.search(r"-\s*\*\*Thư mục Media\*\*:\s*`?([^`\n\r]+)`?", sec_text)
        media_dir = media_match.group(1).strip() if media_match else ""

        bib_match = re.search(r"-\s*\*\*Tài liệu tham khảo\*\*:\s*`?([^`\n\r]+)`?", sec_text)
        references_bib = bib_match.group(1).strip() if bib_match else ""

        name = table_entries.get(golden_id, {}).get("name", golden_id)
        build_cmd = table_entries.get(golden_id, {}).get("build_cmd", "")

        goldens.append({
            "id": golden_id,
            "name": name,
            "doc_type": doc_type,
            "source_dir": source_dir,
            "qmd_template": qmd_template,
            "reference_doc": reference_doc,
            "polish_script": polish_script,
            "media_dir": media_dir,
            "references_bib": references_bib,
            "build_cmd": build_cmd,
        })

    # Nếu section_pattern không bắt được (fallback vào table_entries)
    if not goldens and table_entries:
        for gid, info in table_entries.items():
            goldens.append({
                "id": gid,
                "name": info["name"],
                "doc_type": info["doc_type"],
                "source_dir": info["source_dir"],
                "qmd_template": "",
                "reference_doc": "",
                "polish_script": "",
                "media_dir": "",
                "references_bib": "",
                "build_cmd": info["build_cmd"],
            })

    return goldens


def cmd_list_goldens(args: argparse.Namespace) -> int:
    """Xử lý lệnh `q2w list-goldens`."""
    goldens = load_registry()
    if not goldens:
        print("[WARN] Không tìm thấy mẫu vàng nào trong goldens/registry.md", file=sys.stderr)
        return 1

    if getattr(args, "json", False):
        print(json.dumps(goldens, indent=2, ensure_ascii=False))
        return 0

    print("=" * 80)
    print("🌟 DANH MỤC MẪU VÀNG QUARTO TO WORD (GOLDEN TEMPLATES)")
    print("=" * 80)
    for g in goldens:
        print(f"\n🏷️  Mã mẫu: \033[1;36m{g['id']}\033[0m ({g['name']})")
        print(f"   - Loại tài liệu:  {g['doc_type']}")
        print(f"   - Thư mục nguồn:  {g['source_dir']}/")
        if g.get("reference_doc"):
            print(f"   - Template docx:  {g['reference_doc']}")
        if g.get("polish_script"):
            print(f"   - Script polish:  {g['polish_script']}")
        if g.get("build_cmd"):
            print(f"   - Lệnh build:     {g['build_cmd']}")
    print("\n" + "=" * 80)
    print("💡 Mẹo: Dùng `python3 tools/q2w.py init <golden_id> <target_dir> [doc_title]` để tạo tài liệu mới.")
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    """Xử lý lệnh `q2w init <golden_id> <target_dir> [doc_title]`."""
    golden_id = args.golden_id
    target_dir = Path(args.target_dir).resolve()
    doc_title = args.doc_title or getattr(args, "title", None)

    goldens = load_registry()
    golden_dict = {g["id"]: g for g in goldens}

    if golden_id not in golden_dict:
        available_ids = ", ".join(golden_dict.keys())
        print(f"[ERROR] Mẫu vàng '{golden_id}' không tồn tại trong registry.", file=sys.stderr)
        print(f"Các mẫu vàng khả dụng: {available_ids}", file=sys.stderr)
        return 1

    golden = golden_dict[golden_id]
    source_dir_rel = golden["source_dir"]
    source_dir = (REPO_ROOT / source_dir_rel).resolve()

    if not source_dir.exists():
        print(f"[ERROR] Thư mục bộ khung nguồn không tồn tại: {source_dir}", file=sys.stderr)
        return 1

    # Tạo thư mục đích
    target_dir.mkdir(parents=True, exist_ok=True)

    copied_files = []

    # 1. Tìm và copy reference-doc
    ref_doc_name = Path(golden["reference_doc"]).name if golden.get("reference_doc") else None
    if not ref_doc_name:
        # Tìm file *_template.docx hoặc template_*.docx hoặc custom_*.docx
        candidates = list(source_dir.glob("*template*.docx")) + list(source_dir.glob("custom_*.docx"))
        if candidates:
            ref_doc_name = candidates[0].name

    if ref_doc_name and (source_dir / ref_doc_name).exists():
        shutil.copy2(source_dir / ref_doc_name, target_dir / ref_doc_name)
        copied_files.append(ref_doc_name)
    else:
        # Fallback copy any template docx
        for docx_file in source_dir.glob("*.docx"):
            if "template" in docx_file.name:
                shutil.copy2(docx_file, target_dir / docx_file.name)
                copied_files.append(docx_file.name)
                ref_doc_name = docx_file.name
                break

    # 2. Tìm và copy polish script
    polish_script_name = Path(golden["polish_script"]).name if golden.get("polish_script") else None
    if not polish_script_name:
        polish_candidates = list(source_dir.glob("polish_*.py"))
        if polish_candidates:
            polish_script_name = polish_candidates[0].name

    if polish_script_name and (source_dir / polish_script_name).exists():
        shutil.copy2(source_dir / polish_script_name, target_dir / polish_script_name)
        copied_files.append(polish_script_name)

    # 3. Copy media folder nếu có
    if (source_dir / "media").is_dir():
        shutil.copytree(source_dir / "media", target_dir / "media", dirs_exist_ok=True)
        copied_files.append("media/")

    # 4. Copy references.bib nếu có
    if (source_dir / "references.bib").exists():
        shutil.copy2(source_dir / "references.bib", target_dir / "references.bib")
        copied_files.append("references.bib")

    # 5. Tạo file QMD
    qmd_src_name = Path(golden["qmd_template"]).name if golden.get("qmd_template") else None
    if not qmd_src_name:
        qmd_candidates = list(source_dir.glob("*.qmd"))
        if qmd_candidates:
            qmd_src_name = qmd_candidates[0].name

    qmd_target_name = getattr(args, "qmd_name", None) or qmd_src_name or "document.qmd"
    if not qmd_target_name.endswith(".qmd"):
        qmd_target_name += ".qmd"

    if qmd_src_name and (source_dir / qmd_src_name).exists():
        qmd_content = (source_dir / qmd_src_name).read_text(encoding="utf-8")
    else:
        # Template mặc định
        qmd_content = f"""---
title: "{doc_title or 'Tài Liệu Mới'}"
format:
  docx:
    reference-doc: {ref_doc_name or 'custom_vn_template.docx'}
---

# Nội Dung
"""

    if doc_title:
        # Cập nhật title trong YAML front-matter nếu có
        qmd_content = re.sub(
            r'(^title:\s*)["\'].*?["\']',
            f'\\1"{doc_title}"',
            qmd_content,
            flags=re.MULTILINE,
        )
        # Cập nhật title trong khối custom-style="Title" nếu có
        qmd_content = re.sub(
            r'(:::\s*\{custom-style="Title"\}\s*\n\*\*).*?(\*\*\s*\n:::)',
            f'\\g<1>{doc_title}\\g<2>',
            qmd_content,
        )
        # Cập nhật title ở dòng footer/badge nếu có
        qmd_content = re.sub(
            r'(!\[\]\(media/image\d+\.png\)\{[^\}]*\}\s*\*\*).*?(\*\*)',
            f'\\g<1>{doc_title}\\g<2>',
            qmd_content,
        )

    # Đảm bảo reference-doc trỏ đúng file đã copy
    if ref_doc_name:
        qmd_content = re.sub(
            r'reference-doc:\s*.*',
            f'reference-doc: {ref_doc_name}',
            qmd_content,
        )

    target_qmd_path = target_dir / qmd_target_name
    target_qmd_path.write_text(qmd_content, encoding="utf-8")
    copied_files.append(qmd_target_name)

    # 6. Tạo file README.md hướng dẫn tại thư mục đích
    readme_path = target_dir / "README.md"
    target_rel = os.path.relpath(target_qmd_path, REPO_ROOT)
    readme_content = f"""# {doc_title or golden['name']}

Tài liệu được khởi tạo tự động từ mẫu vàng `{golden_id}` ({golden['name']}) thông qua công cụ CLI `tools/q2w.py`.

## 📁 Cấu Trúc Thư Mục
- `{qmd_target_name}`: File nguồn Quarto Markdown để soạn thảo.
- `{ref_doc_name or 'template.docx'}`: File Word chuẩn tham chiếu (reference-doc).
{f"- `{polish_script_name}`: Script Python hậu xử lý OpenXML." if polish_script_name else ""}
{f"- `media/`: Thư mục chứa hình ảnh và huy hiệu trang trí." if (target_dir / 'media').exists() else ""}
{f"- `references.bib`: Danh mục trích dẫn tài liệu tham khảo BibTeX." if (target_dir / 'references.bib').exists() else ""}

## 🚀 Hướng Dẫn Biên Dịch (Build)

```bash
# Cách 1: Sử dụng công cụ q2w tiện lợi
python3 tools/q2w.py build {target_rel}

# Cách 2: Biên dịch trực tiếp trong thư mục này
quarto render {qmd_target_name} --to docx
{f"python3 {polish_script_name} {target_qmd_path.stem}.docx" if polish_script_name else ""}
```
"""
    readme_path.write_text(readme_content, encoding="utf-8")
    copied_files.append("README.md")

    print(f"🎉 Khởi tạo tài liệu thành công tại: \033[1;32m{target_dir}\033[0m")
    print(f"   - Mẫu vàng:      {golden_id} ({golden['name']})")
    if doc_title:
        print(f"   - Tiêu đề:       {doc_title}")
    print(f"   - File QMD:      {target_qmd_path.name}")
    print(f"   - Tài nguyên:    {', '.join(copied_files)}")
    print(f"\n👉 Soạn thảo nội dung tại `{target_qmd_path}` và build bằng lệnh:")
    print(f"   \033[1;33mpython3 tools/q2w.py build {os.path.relpath(target_qmd_path, Path.cwd())}\033[0m")
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    """Xử lý lệnh `q2w build <target_qmd>`."""
    target_qmd = Path(args.target_qmd).resolve()

    if not target_qmd.exists():
        print(f"[ERROR] File QMD không tồn tại: {args.target_qmd}", file=sys.stderr)
        return 1

    if target_qmd.suffix != ".qmd":
        print(f"[ERROR] File đầu vào phải có định dạng .qmd: {args.target_qmd}", file=sys.stderr)
        return 1

    # Kiểm tra quarto trong hệ thống
    quarto_bin = shutil.which("quarto")
    if not quarto_bin:
        print("[ERROR] Không tìm thấy công cụ `quarto` trong PATH hệ thống.", file=sys.stderr)
        return 1

    qmd_dir = target_qmd.parent
    qmd_stem = target_qmd.stem
    rendered_docx = qmd_dir / f"{qmd_stem}.docx"

    print("=" * 80)
    print(f"🔨 ĐANG BIÊN DỊCH TÀI LIỆU: \033[1;36m{target_qmd.name}\033[0m")
    print(f"   - Thư mục: {qmd_dir}")
    print("=" * 80)

    # 1. Xác định Lua filter
    lua_filter = None
    if not getattr(args, "no_filter", False):
        custom_filter = getattr(args, "lua_filter", None)
        if custom_filter:
            filter_p = Path(custom_filter).resolve()
            if filter_p.exists():
                lua_filter = filter_p
        else:
            default_filter = TOOLS_DIR / "filters" / "custom_styles.lua"
            if default_filter.exists():
                lua_filter = default_filter

    # 2. Chạy quarto render
    render_cmd = [quarto_bin, "render", target_qmd.name, "--to", "docx"]
    if lua_filter:
        render_cmd.extend(["--lua-filter", str(lua_filter)])

    print(f"\n▶ [1/2] Chạy Quarto Render: {' '.join(render_cmd)}")
    render_res = subprocess.run(render_cmd, cwd=str(qmd_dir))
    if render_res.returncode != 0:
        print(f"[ERROR] Quarto render thất bại với mã lỗi {render_res.returncode}", file=sys.stderr)
        return render_res.returncode

    if not rendered_docx.exists():
        print(f"[ERROR] Không tìm thấy file docx kết quả sau khi render: {rendered_docx}", file=sys.stderr)
        return 1

    # 3. Chạy Polish Script nếu có
    if not getattr(args, "no_polish", False):
        polish_script = getattr(args, "polish", None)
        if polish_script:
            polish_path = Path(polish_script).resolve()
        else:
            # Tự động tìm kiếm polish_*.py trong cùng thư mục
            polish_candidates = list(qmd_dir.glob("polish_*.py"))
            polish_path = polish_candidates[0] if polish_candidates else None

        if polish_path and polish_path.exists():
            print(f"\n▶ [2/2] Kích hoạt OpenXML Polish: {polish_path.name}")
            polish_cmd = [PYTHON_BIN, str(polish_path), str(rendered_docx)]
            doc_title = getattr(args, "title", None)
            if doc_title:
                polish_cmd.append(doc_title)

            # Đảm bảo PYTHONPATH chứa repo root và tools dir để script polish luôn import được openxml_core
            env = os.environ.copy()
            py_paths = [str(REPO_ROOT), str(TOOLS_DIR)]
            if "PYTHONPATH" in env:
                py_paths.append(env["PYTHONPATH"])
            env["PYTHONPATH"] = os.pathsep.join(py_paths)

            polish_res = subprocess.run(polish_cmd, cwd=str(qmd_dir), env=env)
            if polish_res.returncode != 0:
                print(f"[ERROR] Polish script thất bại với mã lỗi {polish_res.returncode}", file=sys.stderr)
                return polish_res.returncode
        else:
            print("\n▶ [2/2] Bỏ qua bước hậu xử lý Polish (không tìm thấy script polish_*.py trong thư mục).")
    else:
        print("\n▶ [2/2] Bỏ qua bước Polish do người dùng chỉ định --no-polish.")

    print("\n" + "=" * 80)
    print(f"✅ HOÀN TẤT BIÊN DỊCH: \033[1;32m{rendered_docx}\033[0m ({rendered_docx.stat().st_size:,} bytes)")
    print("=" * 80)
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    """Xử lý lệnh `q2w diff <target_qmd> <template_docx> [options]`."""
    render_and_compare_sh = TOOLS_DIR / "render_and_compare.sh"
    if not render_and_compare_sh.exists():
        print(f"[ERROR] Không tìm thấy script {render_and_compare_sh}", file=sys.stderr)
        return 1

    cmd = ["bash", str(render_and_compare_sh), str(args.target_qmd), str(args.template_docx)]

    if getattr(args, "out", None):
        cmd.extend(["--out", str(args.out)])
    if getattr(args, "mode", None):
        cmd.extend(["--mode", str(args.mode)])
    if getattr(args, "dpi", None):
        cmd.extend(["--dpi", str(args.dpi)])
    if getattr(args, "threshold", None):
        cmd.extend(["--threshold", str(args.threshold)])
    if getattr(args, "polish", None):
        cmd.extend(["--polish", str(args.polish)])
    if getattr(args, "title", None):
        cmd.extend(["--title", str(args.title)])
    if getattr(args, "filter", None):
        cmd.extend(["--filter", str(args.filter)])
    if getattr(args, "no_filter", False):
        cmd.append("--no-filter")

    res = subprocess.run(cmd, cwd=str(REPO_ROOT))
    return res.returncode


def create_parser() -> argparse.ArgumentParser:
    """Khởi tạo CLI ArgumentParser với các subcommands."""
    parser = argparse.ArgumentParser(
        prog="q2w",
        description="🛠️ Quarto-2-Word (q2w) CLI - Công cụ hỗ trợ scaffold mẫu vàng và build 1 lệnh",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Ví dụ sử dụng:
  # 1. Liệt kê các mẫu vàng hiện có:
  python3 tools/q2w.py list-goldens

  # 2. Khởi tạo tài liệu mới từ mẫu vàng:
  python3 tools/q2w.py init homework-math7 ./quarto-homework-test "PHIẾU BÀI TẬP SỐ 1"

  # 3. Biên dịch và tự động polish OpenXML trong 1 lệnh:
  python3 tools/q2w.py build ./quarto-homework-test/homework.qmd

  # 4. So sánh trực quan thị giác:
  python3 tools/q2w.py diff ./quarto-homework-test/homework.qmd ./quarto-homework-test/homework_template.docx --mode template
""",
    )

    subparsers = parser.add_subparsers(dest="subcommand", title="Các lệnh hỗ trợ", required=True)

    # Subcommand: list-goldens
    p_list = subparsers.add_parser("list-goldens", help="Liệt kê các mẫu vàng trong registry")
    p_list.add_argument("--json", action="store_true", help="Xuất kết quả dưới định dạng JSON")
    p_list.set_defaults(func=cmd_list_goldens)

    # Subcommand: init
    p_init = subparsers.add_parser("init", help="Khởi tạo tài liệu mới từ mẫu vàng (scaffold)")
    p_init.add_argument("golden_id", help="Mã định danh mẫu vàng (ví dụ: homework-math7, academic-report-vn)")
    p_init.add_argument("target_dir", help="Thư mục đích lưu tài liệu mới")
    p_init.add_argument("doc_title", nargs="?", default=None, help="Tiêu đề tài liệu ban đầu (tùy chọn)")
    p_init.add_argument("-t", "--title", dest="title", default=None, help="Tiêu đề tài liệu")
    p_init.add_argument("--name", dest="qmd_name", default=None, help="Tên file QMD đích (mặc định theo file mẫu)")
    p_init.set_defaults(func=cmd_init)

    # Subcommand: build
    p_build = subparsers.add_parser("build", help="Biên dịch Quarto sang Docx và tự động kích hoạt script polish OpenXML")
    p_build.add_argument("target_qmd", help="Đường dẫn file .qmd cần biên dịch")
    p_build.add_argument("-t", "--title", default=None, help="Tiêu đề tài liệu truyền vào polish script")
    p_build.add_argument("-p", "--polish", default=None, help="Đường dẫn script polish tùy chỉnh")
    p_build.add_argument("--no-polish", action="store_true", help="Bỏ qua bước polish OpenXML")
    p_build.add_argument("-f", "--filter", dest="lua_filter", default=None, help="Pandoc Lua filter")
    p_build.add_argument("--no-filter", action="store_true", help="Tắt tự động áp dụng Lua filter mặc định")
    p_build.set_defaults(func=cmd_build)

    # Subcommand: diff
    p_diff = subparsers.add_parser("diff", help="So sánh trực quan thị giác giữa file render và template mẫu")
    p_diff.add_argument("target_qmd", help="Đường dẫn file .qmd đầu vào")
    p_diff.add_argument("template_docx", help="Đường dẫn file Word mẫu gốc cần đối chiếu")
    p_diff.add_argument("-o", "--out", default=None, help="Thư mục lưu kết quả so sánh")
    p_diff.add_argument("-m", "--mode", choices=["full", "template"], default="full", help="Chế độ so sánh (full hoặc template)")
    p_diff.add_argument("-r", "--dpi", type=int, default=150, help="Độ phân giải chụp ảnh trang (DPI)")
    p_diff.add_argument("-t", "--threshold", type=float, default=None, help="Ngưỡng tương đồng đạt chuẩn (%%)")
    p_diff.add_argument("-p", "--polish", default=None, help="Script polish OpenXML")
    p_diff.add_argument("--title", default=None, help="Tiêu đề tài liệu truyền vào polish script")
    p_diff.add_argument("-f", "--filter", default=None, help="Pandoc Lua filter")
    p_diff.add_argument("--no-filter", action="store_true", help="Tắt tự động áp dụng Lua filter mặc định")
    p_diff.set_defaults(func=cmd_diff)

    return parser


def main() -> int:
    parser = create_parser()
    if len(sys.argv) == 1:
        parser.print_help()
        return 0

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
