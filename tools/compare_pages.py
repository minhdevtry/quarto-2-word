#!/usr/bin/env python3
"""
compare_pages.py - Visual comparison tool for document page image directories.

Compares template page images against candidate page images, generates similarity scores,
high-contrast visual difference overlays (diff-*.png), side-by-side composite images (side-*.png),
and outputs both report.json and report.md.

Usage:
    tools/compare_pages.py <template_dir> <candidate_dir> [--out <dir>] [--threshold 98.0]
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

# Auto-reexec with virtualenv python if numpy / scipy / PIL not in current environment
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import uniform_filter, label, find_objects, binary_dilation
except ImportError:
    venv_py = Path(__file__).resolve().parent / ".venv" / "bin" / "python3"
    if venv_py.exists() and sys.executable != str(venv_py):
        os.execv(str(venv_py), [str(venv_py)] + sys.argv)
    else:
        print("[ERROR] Required packages (numpy, Pillow, scipy) not found.", file=sys.stderr)
        print("Please run: python3 -m venv tools/.venv && tools/.venv/bin/pip install -r tools/requirements.txt", file=sys.stderr)
        sys.exit(1)


def get_font(size=14, bold=False):
    """Load TrueType font with UTF-8 / Vietnamese support or fallback to default."""
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def find_page_images(directory):
    """
    Find and sort page images in a directory.
    Returns a dict {page_num: Path}.
    """
    dir_path = Path(directory).resolve()
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {dir_path}")

    valid_exts = {".png", ".jpg", ".jpeg", ".webp"}
    all_files = [f for f in dir_path.iterdir() if f.is_file() and f.suffix.lower() in valid_exts]

    pages = {}
    for f in all_files:
        match = re.search(r'(?:page[-_]?)?(\d+)', f.stem, re.IGNORECASE)
        if match:
            num = int(match.group(1))
            pages[num] = f
        else:
            pages[len(pages) + 1] = f

    return dict(sorted(pages.items()))


def compute_ssim_map(gray_a, gray_b, win_size=11):
    """
    Compute structural similarity index map between two 2D float32 grayscale images in [0, 255].
    """
    c1 = (0.01 * 255.0) ** 2
    c2 = (0.03 * 255.0) ** 2

    mu1 = uniform_filter(gray_a, size=win_size)
    mu2 = uniform_filter(gray_b, size=win_size)

    mu1_sq = mu1 * mu1
    mu2_sq = mu2 * mu2
    mu1_mu2 = mu1 * mu2

    sigma1_sq = np.maximum(uniform_filter(gray_a * gray_a, size=win_size) - mu1_sq, 0)
    sigma2_sq = np.maximum(uniform_filter(gray_b * gray_b, size=win_size) - mu2_sq, 0)
    sigma12 = uniform_filter(gray_a * gray_b, size=win_size) - mu1_mu2

    num = (2.0 * mu1_mu2 + c1) * (2.0 * sigma12 + c2)
    den = (mu1_sq + mu2_sq + c1) * (sigma1_sq + sigma2_sq + c2)

    return num / den


def locate_box_description(x1, y1, x2, y2, total_w, total_h):
    """Generate human-readable location description for a bounding box."""
    rel_y = (y1 + y2) / 2.0 / total_h
    rel_x = (x1 + x2) / 2.0 / total_w

    if rel_y < 0.15:
        y_loc = "Đầu trang (Header / Tiêu đề)"
    elif rel_y > 0.88:
        y_loc = "Chân trang (Footer / Số trang)"
    elif rel_y < 0.40:
        y_loc = "Nửa trên trang (Thân bài)"
    elif rel_y < 0.70:
        y_loc = "Giữa trang (Thân bài / Bảng)"
    else:
        y_loc = "Nửa dưới trang (Thân bài / Bài tập)"

    if rel_x < 0.35:
        x_loc = "bên trái"
    elif rel_x > 0.65:
        x_loc = "bên phải"
    else:
        x_loc = "ở giữa"

    return f"{y_loc} ({x_loc})"


def compare_single_page(img_a_path, img_b_path, out_diff_path, out_side_path, page_num, threshold=98.0):
    """
    Compare a single pair of page images and create diff and side-by-side images.
    """
    img_a = Image.open(img_a_path).convert("RGB")
    img_b = Image.open(img_b_path).convert("RGB")

    w_orig_b, h_orig_b = img_b.size
    w, h = img_a.size

    # Resize candidate to match template dimension if differing
    size_adjusted = False
    if img_b.size != (w, h):
        img_b = img_b.resize((w, h), Image.Resampling.LANCZOS)
        size_adjusted = True

    arr_a = np.array(img_a, dtype=np.float32)
    arr_b = np.array(img_b, dtype=np.float32)

    # Grayscale conversion
    gray_a = 0.299 * arr_a[:, :, 0] + 0.587 * arr_a[:, :, 1] + 0.114 * arr_a[:, :, 2]
    gray_b = 0.299 * arr_b[:, :, 0] + 0.587 * arr_b[:, :, 1] + 0.114 * arr_b[:, :, 2]

    # Calculate SSIM
    ssim_map = compute_ssim_map(gray_a, gray_b, win_size=11)
    ssim_score = max(0.0, min(100.0, float(np.mean(ssim_map)) * 100.0))

    # Calculate Pixel Differences
    abs_diff = np.abs(gray_a - gray_b)
    diff_mask = abs_diff > 25
    diff_pixel_pct = float(np.mean(diff_mask)) * 100.0

    # Content in Template but missing/lighter in Candidate -> RED
    missing_mask = (gray_b - gray_a > 30) & (gray_a < 215)
    # Content in Candidate but not in Template -> BLUE / CYAN
    extra_mask = (gray_a - gray_b > 30) & (gray_b < 215)
    # Style/Color diff
    color_diff = (np.max(np.abs(arr_a - arr_b), axis=2) > 45) & ~diff_mask

    # Build High-Contrast Visual Diff Image
    # Base: Faded readable background from candidate
    base_bg = np.array(img_b, dtype=np.uint8) // 3 + 170
    diff_rgb = np.stack([base_bg[:, :, 0], base_bg[:, :, 1], base_bg[:, :, 2]], axis=2)

    # Colorize
    diff_rgb[missing_mask] = [230, 20, 40]     # Red: Missing from candidate
    diff_rgb[extra_mask] = [0, 130, 255]       # Cyan/Blue: Extra in candidate
    diff_rgb[color_diff] = [220, 0, 180]       # Magenta: Color shift

    diff_img = Image.fromarray(diff_rgb)
    draw_diff = ImageDraw.Draw(diff_img)

    # Cluster differences into bounding boxes
    dilation_struct = np.ones((19, 19), dtype=bool)
    dilated_diff = binary_dilation(diff_mask | color_diff, structure=dilation_struct)
    labeled, num_features = label(dilated_diff)
    objects = find_objects(labeled)

    boxes = []
    box_font = get_font(12, bold=True)
    box_id = 1
    for obj in objects:
        y_slice, x_slice = obj
        bw = x_slice.stop - x_slice.start
        bh = y_slice.stop - y_slice.start
        area = bw * bh
        if area >= 350 and bw >= 8 and bh >= 8:
            x1, y1, x2, y2 = x_slice.start, y_slice.start, x_slice.stop, y_slice.stop
            loc_desc = locate_box_description(x1, y1, x2, y2, w, h)
            boxes.append({
                "id": box_id,
                "x1": int(x1),
                "y1": int(y1),
                "x2": int(x2),
                "y2": int(y2),
                "width": int(bw),
                "height": int(bh),
                "area": int(area),
                "location": loc_desc
            })

            # Draw box on diff image
            draw_diff.rectangle([x1, y1, x2, y2], outline=(255, 60, 0), width=3)
            # Draw badge [1]
            badge_text = f"[{box_id}]"
            draw_diff.rectangle([x1, max(0, y1 - 18), x1 + 28, y1], fill=(255, 60, 0))
            draw_diff.text((x1 + 3, max(0, y1 - 17)), badge_text, fill=(255, 255, 255), font=box_font)
            box_id += 1

    diff_img.save(out_diff_path)

    # Build Side-by-Side Composite Image
    banner_height = 80
    header_bar_height = 36
    footer_legend_height = 40
    gap = 20
    panel_w = w
    panel_h = h
    total_w = panel_w * 3 + gap * 4
    total_h = banner_height + header_bar_height + panel_h + footer_legend_height + gap * 2

    side_img = Image.new("RGB", (total_w, total_h), (240, 243, 246))
    draw_side = ImageDraw.Draw(side_img)

    # Top Banner
    is_pass = ssim_score >= threshold
    banner_bg = (38, 140, 68) if is_pass else (204, 41, 41)
    draw_side.rectangle([0, 0, total_w, banner_height], fill=banner_bg)

    title_font = get_font(24, bold=True)
    sub_font = get_font(15, bold=False)
    panel_title_font = get_font(14, bold=True)
    legend_font = get_font(13, bold=False)

    status_str = "ĐẠT (PASS)" if is_pass else "LỆCH (FAIL)"
    draw_side.text(
        (gap, 14),
        f"TRANG {page_num:02d} — ĐỘ TƯƠNG ĐỒNG: {ssim_score:.2f}%  [{status_str}]",
        fill=(255, 255, 255),
        font=title_font
    )
    draw_side.text(
        (gap, 48),
        f"Ngưỡng yêu cầu: {threshold:.1f}%  |  Điểm lệch điểm ảnh: {diff_pixel_pct:.2f}%  |  Số vùng lệch phát hiện: {len(boxes)}",
        fill=(230, 240, 250),
        font=sub_font
    )

    # Panel Coordinates
    y_panels = banner_height + gap + header_bar_height
    x_panel1 = gap
    x_panel2 = gap * 2 + panel_w
    x_panel3 = gap * 3 + panel_w * 2

    # Panel Headers
    def draw_panel_header(x, title, bg_color):
        draw_side.rectangle([x, banner_height + gap, x + panel_w, y_panels - 4], fill=bg_color)
        draw_side.text((x + 12, banner_height + gap + 7), title, fill=(255, 255, 255), font=panel_title_font)

    draw_panel_header(x_panel1, "1. MẪU GỐC (TEMPLATE / EXPECTED)", (44, 62, 80))
    draw_panel_header(x_panel2, "2. THÀNH PHẨM (GENERATED / ACTUAL)", (30, 90, 150))
    draw_panel_header(x_panel3, "3. VÙNG LỆCH (VISUAL DIFF OVERLAY)", (130, 40, 100))

    # Paste 3 panels
    side_img.paste(img_a, (x_panel1, y_panels))
    side_img.paste(img_b, (x_panel2, y_panels))
    side_img.paste(diff_img, (x_panel3, y_panels))

    # Draw border around each panel
    for x in [x_panel1, x_panel2, x_panel3]:
        draw_side.rectangle([x, y_panels, x + panel_w, y_panels + panel_h], outline=(180, 190, 200), width=2)

    # Legend at bottom
    y_legend = y_panels + panel_h + 10
    # Red swatch
    draw_side.rectangle([x_panel3, y_legend, x_panel3 + 16, y_legend + 16], fill=(230, 20, 40))
    draw_side.text((x_panel3 + 22, y_legend), "Đỏ: Có trong mẫu nhưng thiếu ở thành phẩm", fill=(40, 40, 40), font=legend_font)
    # Blue swatch
    y_legend2 = y_legend + 20
    draw_side.rectangle([x_panel3, y_legend2, x_panel3 + 16, y_legend2 + 16], fill=(0, 130, 255))
    draw_side.text((x_panel3 + 22, y_legend2), "Xanh: Thừa / Lệch vị trí ở thành phẩm", fill=(40, 40, 40), font=legend_font)

    side_img.save(out_side_path)

    return {
        "page": page_num,
        "score": round(ssim_score, 2),
        "diff_pixel_pct": round(diff_pixel_pct, 2),
        "status": "PASS" if is_pass else "FAIL",
        "size_adjusted": size_adjusted,
        "template_size": [w, h],
        "candidate_size": [w_orig_b, h_orig_b],
        "diff_boxes_count": len(boxes),
        "diff_boxes": boxes[:10],
        "diff_image": out_diff_path.name,
        "side_image": out_side_path.name,
    }


def create_missing_page_entry(page_num, is_template_missing, out_dir):
    """Record entry when page exists in one document but missing in the other."""
    status = "EXTRA_PAGE" if is_template_missing else "MISSING_PAGE"
    msg = "Trang thừa ở thành phẩm (Mẫu không có trang này)" if is_template_missing else "Trang thiếu ở thành phẩm (Mẫu có nhưng thành phẩm không có)"
    return {
        "page": page_num,
        "score": 0.0,
        "diff_pixel_pct": 100.0,
        "status": status,
        "note": msg,
        "diff_boxes_count": 0,
        "diff_boxes": [],
        "diff_image": None,
        "side_image": None,
    }


def generate_reports(results, out_dir, template_dir, candidate_dir, threshold, mode="full"):
    """Generate report.json and report.md."""
    out_dir = Path(out_dir)

    total_template = results["template_pages"]
    total_candidate = results["candidate_pages"]
    page_count_match = (total_template == total_candidate) if mode == "full" else (total_candidate >= total_template)
    pages_data = results["pages"]

    # Calculate overall score and worst page among evaluated pages
    valid_scores = [p["score"] for p in pages_data if p.get("score") is not None]
    overall_score = round(float(np.mean(valid_scores)), 2) if valid_scores else 0.0

    scored_pages = [p for p in pages_data if p.get("score") is not None]
    worst_page_entry = min(scored_pages, key=lambda p: p["score"]) if scored_pages else None
    worst_page = worst_page_entry["page"] if worst_page_entry else None
    worst_score = worst_page_entry["score"] if worst_page_entry else 0.0

    # Also find worst compared page with image (score > 0) if worst_page is missing/extra
    compared_pages = [p for p in pages_data if p["status"] not in ("MISSING_PAGE", "EXTRA_PAGE", "INFO", "SKIPPED")]
    worst_compared_entry = min(compared_pages, key=lambda p: p["score"]) if compared_pages else None

    if mode == "template":
        all_pages_passed = all(p["status"] == "PASS" for p in pages_data if p["status"] not in ("INFO", "SKIPPED"))
    else:
        all_pages_passed = all(p["status"] == "PASS" for p in pages_data)

    passed = bool(page_count_match and all_pages_passed and overall_score >= threshold)

    summary = {
        "mode": mode,
        "template_dir": str(template_dir),
        "candidate_dir": str(candidate_dir),
        "template_pages": total_template,
        "candidate_pages": total_candidate,
        "page_count_match": page_count_match,
        "threshold": float(threshold),
        "overall_score": overall_score,
        "worst_page": worst_page,
        "worst_score": worst_score,
        "passed": passed,
        "pages": pages_data
    }

    # 1. Write report.json
    json_path = out_dir / "report.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # 2. Write report.md
    status_badge = "✅ **PASS (ĐẠT)**" if passed else "❌ **FAIL (CHƯA ĐẠT)**"
    if mode == "template":
        page_match_str = f"{total_template} trang mẫu vs {total_candidate} trang thành phẩm" + (" (Hợp lệ cho Template)" if page_count_match else " ⚠️ **(Thiếu trang so với mẫu!)**")
        mode_desc = "- **Chế độ so sánh**: `template` (So sánh mẫu reference-doc, bỏ qua phạt điểm trang nội dung sinh thêm)"
    else:
        page_match_str = f"{total_template} trang vs {total_candidate} trang" + (" (Khớp)" if page_count_match else " ⚠️ **(Lệch số trang!)**")
        mode_desc = "- **Chế độ so sánh**: `full` (So sánh đối chiếu toàn bộ từng trang)"

    md_lines = [
        "# 📊 Báo Cáo So Sánh Trực Quan DOCX",
        "",
        f"- **Kết quả tổng quan**: {status_badge}",
        mode_desc,
        f"- **Điểm tương đồng trung bình**: **`{overall_score:.2f}%`** (Ngưỡng yêu cầu: `{threshold:.1f}%`)",
        f"- **Số trang (Mẫu ↔ Thành phẩm)**: {page_match_str}",
        f"- **Trang lệch nhiều nhất**: **Trang {worst_page}** (`{worst_score:.2f}%`)",
        "",
        "## 📑 Chi Tiết Từng Trang",
        "",
        "| Trang | Điểm SSIM | Trạng thái | Lệch Pixels | Vùng lệch chính | Ảnh đối chiếu |",
        "| :---: | :---: | :---: | :---: | :--- | :---: |"
    ]

    for p in pages_data:
        p_num = p["page"]
        p_score = p["score"]
        p_status = p["status"]
        p_diff_pct = p.get("diff_pixel_pct", 0.0)

        if p_status == "PASS":
            status_icon = "✅ PASS"
        elif p_status in ("INFO", "SKIPPED"):
            status_icon = "ℹ️ INFO"
        else:
            status_icon = f"❌ {p_status}"

        boxes = p.get("diff_boxes", [])
        if p_status in ("MISSING_PAGE", "EXTRA_PAGE", "INFO", "SKIPPED"):
            loc_summary = p.get("note", "Lệch toàn bộ trang")
        elif not boxes:
            loc_summary = "Khớp chuẩn, không lệch đáng kể"
        else:
            top_locs = list(dict.fromkeys([b["location"] for b in boxes[:3]]))
            loc_summary = f"{len(boxes)} vùng: " + "; ".join(top_locs)

        side_img_name = p.get("side_image") or "-"
        score_str = f"**{p_score:.2f}%**" if p_score is not None else "`N/A`"
        diff_str = f"`{p_diff_pct:.2f}%`" if p_diff_pct is not None else "`-`"
        md_lines.append(
            f"| **Trang {p_num:02d}** | {score_str} | {status_icon} | {diff_str} | {loc_summary} | `{side_img_name}` |"
        )

    md_lines.append("")
    md_lines.append("## 🔍 Phân Tích & Hướng Dẫn Sửa Đổi")
    md_lines.append("")

    if passed:
        md_lines.append("🎉 Tài liệu thành phẩm đã đạt chuẩn tương đồng thị giác so với file mẫu.")
    else:
        if not page_count_match:
            if mode == "full":
                md_lines.append(f"- ⚠️ **Lệch số lượng trang**: Mẫu có `{total_template}` trang nhưng thành phẩm tạo ra `{total_candidate}` trang. Cần kiểm tra lại ngắt trang (`keepNext`, `cantSplit`, margins hoặc cỡ chữ).")
            else:
                md_lines.append(f"- ⚠️ **Thiếu số lượng trang**: Thành phẩm tạo ra `{total_candidate}` trang ít hơn mẫu `{total_template}` trang.")
        
        target_eval_entry = worst_compared_entry if worst_compared_entry else worst_page_entry
        if target_eval_entry:
            t_page = target_eval_entry["page"]
            t_score = target_eval_entry["score"]
            t_side = target_eval_entry.get("side_image")
            md_lines.append(f"- 🎯 **Trang cần ưu tiên sửa**: **Trang {t_page}** có độ tương đồng thấp nhất trong các trang đối chiếu ({t_score:.2f}%).")
            w_boxes = target_eval_entry.get("diff_boxes", [])
            if w_boxes:
                md_lines.append("  - Các khu vực phát hiện lệch lớn:")
                for b in w_boxes[:5]:
                    md_lines.append(f"    - **[{b['id']}] {b['location']}**: diện tích lệch ~ {b['area']} px.")
            if t_side:
                md_lines.append(f"  - Xem ảnh đối chiếu trực quan tại: `{t_side}`")

    md_path = out_dir / "report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    return summary, md_path, json_path


def main():
    parser = argparse.ArgumentParser(
        description="Visual page-by-page comparison tool for DOCX rendered page images.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  %(prog)s /tmp/template_pages /tmp/rendered_pages --out ./diff_report --threshold 98.0
  %(prog)s /tmp/template_pages /tmp/rendered_pages --mode template --out ./diff_report
"""
    )
    parser.add_argument("template_dir", help="Directory containing template page images")
    parser.add_argument("candidate_dir", help="Directory containing candidate/rendered page images")
    parser.add_argument("-o", "--out", default=None, help="Output directory for diff images and reports (default: candidate_dir/diff)")
    parser.add_argument("-m", "--mode", choices=["full", "template"], default="full", help="Comparison mode: 'full' for exact page-by-page match, 'template' for reference-doc/style verification without penalizing candidate extra pages (default: full)")
    parser.add_argument("-t", "--threshold", type=float, default=None, help="Similarity percentage threshold (default: 98.0 for full, 80.0 for template)")

    args = parser.parse_args()

    mode = args.mode
    threshold = args.threshold if args.threshold is not None else (80.0 if mode == "template" else 98.0)

    template_dir = Path(args.template_dir).resolve()
    candidate_dir = Path(args.candidate_dir).resolve()

    out_dir = Path(args.out).resolve() if args.out else candidate_dir / "diff"
    out_dir.mkdir(parents=True, exist_ok=True)

    template_pages = find_page_images(template_dir)
    candidate_pages = find_page_images(candidate_dir)

    print(f"[compare_pages] Mode:            {mode}")
    print(f"[compare_pages] Template pages:  {len(template_pages)} (from {template_dir})")
    print(f"[compare_pages] Candidate pages: {len(candidate_pages)} (from {candidate_dir})")
    print(f"[compare_pages] Output dir:      {out_dir}")
    print(f"[compare_pages] Threshold:       {threshold:.1f}%")

    all_page_nums = sorted(set(template_pages.keys()) | set(candidate_pages.keys()))
    if not all_page_nums:
        print("[ERROR] No page images found in specified directories.", file=sys.stderr)
        sys.exit(1)

    page_results = []
    for p_num in all_page_nums:
        in_template = p_num in template_pages
        in_candidate = p_num in candidate_pages

        if in_template and in_candidate:
            diff_img_path = out_dir / f"diff-{p_num:03d}.png"
            side_img_path = out_dir / f"side-{p_num:03d}.png"
            res = compare_single_page(
                template_pages[p_num],
                candidate_pages[p_num],
                diff_img_path,
                side_img_path,
                page_num=p_num,
                threshold=threshold
            )
            page_results.append(res)
            print(f"  -> Page {p_num:02d}: Score = {res['score']:.2f}% ({res['status']}) | Diff Pixels: {res['diff_pixel_pct']:.2f}%")
        elif in_template and not in_candidate:
            res = create_missing_page_entry(p_num, is_template_missing=False, out_dir=out_dir)
            page_results.append(res)
            print(f"  -> Page {p_num:02d}: MISSING IN CANDIDATE (Score = 0.0%)")
        else:
            if mode == "template":
                res = {
                    "page": p_num,
                    "score": None,
                    "diff_pixel_pct": None,
                    "status": "INFO",
                    "note": "Trang nội dung sinh thêm từ mẫu (Bỏ qua so sánh điểm ở chế độ template)",
                    "diff_boxes_count": 0,
                    "diff_boxes": [],
                    "diff_image": None,
                    "side_image": None,
                }
                page_results.append(res)
                print(f"  -> Page {p_num:02d}: EXTRA IN CANDIDATE (Template mode: Skipped score penalty)")
            else:
                res = create_missing_page_entry(p_num, is_template_missing=True, out_dir=out_dir)
                page_results.append(res)
                print(f"  -> Page {p_num:02d}: EXTRA IN CANDIDATE (Score = 0.0%)")

    raw_results = {
        "template_pages": len(template_pages),
        "candidate_pages": len(candidate_pages),
        "pages": page_results
    }

    summary, md_path, json_path = generate_reports(
        raw_results,
        out_dir,
        template_dir,
        candidate_dir,
        threshold,
        mode=mode
    )

    print("\n=== SUMMARY REPORT ===")
    print(f"Mode:             {summary['mode']}")
    print(f"Overall Score:    {summary['overall_score']:.2f}% (Threshold: {threshold:.1f}%)")
    print(f"Page Count Match: {summary['page_count_match']} ({summary['template_pages']} vs {summary['candidate_pages']})")
    print(f"Worst Page:       Page {summary['worst_page']} ({summary['worst_score']:.2f}%)")
    print(f"Result:           {'PASSED' if summary['passed'] else 'FAILED'}")
    print(f"Report Markdown:  {md_path}")
    print(f"Report JSON:      {json_path}")

    # Exit code: 0 if passed, 1 if not passed
    sys.exit(0 if summary["passed"] else 1)


if __name__ == '__main__':
    main()
