#!/usr/bin/env bash
set -e

# ==============================================================================
# render_and_compare.sh - One-shot render, page capture, and visual diff pipeline
#
# Syntax:
#   ./tools/render_and_compare.sh <file.qmd> <template.docx> [OPTIONS]
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Detect python executable (prefer tools/.venv if available)
if [[ -f "$SCRIPT_DIR/.venv/bin/python3" ]]; then
    PYTHON_BIN="$SCRIPT_DIR/.venv/bin/python3"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
else
    echo "[ERROR] Python 3 not found." >&2
    exit 1
fi

show_help() {
    cat << HELP_USAGE
Sử dụng:
  $(basename "$0") <file.qmd> <template.docx> [TÙY CHỌN]

Mô tả:
  Quy trình one-shot:
    1. Biên dịch Quarto Markdown (.qmd) -> DOCX
    2. (Tùy chọn) Chạy script hậu xử lý XML / layout (--polish)
    3. Chuyển đổi file mẫu và file thành phẩm thành ảnh từng trang (docx2png)
    4. So sánh trực quan thị giác từng trang (compare_pages)
    5. Xuất báo cáo report.json, report.md và ảnh đối chiếu side-by-side (side-*.png)

Tham số bắt buộc:
  file.qmd             Đường dẫn file Quarto Markdown đầu vào
  template.docx        Đường dẫn file Word mẫu gốc cần bám theo

Tùy chọn:
  -o, --out <dir>      Thư mục lưu kết quả và ảnh đối chiếu (Mặc định: ./comparison_<qmd_name>)
  -m, --mode <mode>    Chế độ so sánh: full (toàn bộ từng trang) hoặc template (mẫu sạch 1 trang) (Mặc định: full)
  -r, --dpi <N>        Độ phân giải khi chụp ảnh trang (Mặc định: 150)
  -f, --filter <lua>   Pandoc Lua filter (Mặc định: tools/filters/custom_styles.lua nếu có)
  -p, --polish <py>    Script Python hậu xử lý DOCX sau khi render (e.g. polish_homework_docx.py)
  -t, --threshold <N>  Ngưỡng tương đồng đạt chuẩn theo % (Mặc định: 98.0 cho full, 80.0 cho template)
  --title <text>       Tiêu đề tài liệu truyền vào polish script
  --no-filter          Tắt tự động áp dụng Lua filter mặc định
  -h, --help           Hiển thị hướng dẫn sử dụng

Ví dụ:
  ./tools/render_and_compare.sh quarto-homework/homework.qmd quarto-homework/homework_template.docx \
      --polish quarto-homework/polish_homework_docx.py \
      --mode template --out /tmp/hw_compare
HELP_USAGE
}

# Defaults
QMD_FILE=""
TEMPLATE_DOCX=""
OUT_DIR=""
MODE="full"
DPI="150"
POLISH_SCRIPT=""
THRESHOLD=""
DOC_TITLE=""
FILTER_SCRIPT=""
NO_FILTER=false

# Parse arguments
while [[ $# -gt 0 ]]; do
    case "$1" in
        -h|--help)
            show_help
            exit 0
            ;;
        -o|--out)
            OUT_DIR="$2"
            shift 2
            ;;
        -m|--mode)
            MODE="$2"
            shift 2
            ;;
        -r|--dpi)
            DPI="$2"
            shift 2
            ;;
        -f|--filter)
            FILTER_SCRIPT="$2"
            shift 2
            ;;
        --no-filter)
            NO_FILTER=true
            shift
            ;;
        -p|--polish)
            POLISH_SCRIPT="$2"
            shift 2
            ;;
        -t|--threshold)
            THRESHOLD="$2"
            shift 2
            ;;
        --title)
            DOC_TITLE="$2"
            shift 2
            ;;
        -*)
            echo "[ERROR] Tùy chọn không hợp lệ: $1" >&2
            show_help
            exit 1
            ;;
        *)
            if [[ -z "$QMD_FILE" ]]; then
                QMD_FILE="$1"
            elif [[ -z "$TEMPLATE_DOCX" ]]; then
                TEMPLATE_DOCX="$1"
            else
                echo "[ERROR] Tham số dư thừa: $1" >&2
                show_help
                exit 1
            fi
            shift
            ;;
    esac
done

if [[ "$MODE" != "full" && "$MODE" != "template" ]]; then
    echo "[ERROR] Chế độ so sánh không hợp lệ: $MODE (chỉ chấp nhận 'full' hoặc 'template')" >&2
    exit 1
fi

# Resolve Lua filter path
ACTIVE_FILTER=""
if [[ "$NO_FILTER" != "true" ]]; then
    if [[ -n "$FILTER_SCRIPT" ]]; then
        if [[ ! -f "$FILTER_SCRIPT" ]]; then
            echo "[ERROR] Lua filter không tồn tại: $FILTER_SCRIPT" >&2
            exit 1
        fi
        ACTIVE_FILTER="$(cd "$(dirname "$FILTER_SCRIPT")" && pwd)/$(basename "$FILTER_SCRIPT")"
    elif [[ -f "$SCRIPT_DIR/filters/custom_styles.lua" ]]; then
        ACTIVE_FILTER="$SCRIPT_DIR/filters/custom_styles.lua"
    fi
fi

if [[ -z "$QMD_FILE" || -z "$TEMPLATE_DOCX" ]]; then
    echo "[ERROR] Thiếu tham số bắt buộc: file.qmd và template.docx" >&2
    show_help
    exit 1
fi

if [[ ! -f "$QMD_FILE" ]]; then
    echo "[ERROR] File QMD không tồn tại: $QMD_FILE" >&2
    exit 1
fi

if [[ ! -f "$TEMPLATE_DOCX" ]]; then
    echo "[ERROR] File template không tồn tại: $TEMPLATE_DOCX" >&2
    exit 1
fi

if ! command -v quarto >/dev/null 2>&1; then
    echo "[ERROR] Quarto không được tìm thấy trong PATH." >&2
    exit 1
fi

# Resolve absolute paths
QMD_FILE="$(cd "$(dirname "$QMD_FILE")" && pwd)/$(basename "$QMD_FILE")"
TEMPLATE_DOCX="$(cd "$(dirname "$TEMPLATE_DOCX")" && pwd)/$(basename "$TEMPLATE_DOCX")"
QMD_DIR="$(dirname "$QMD_FILE")"
QMD_STEM="$(basename "$QMD_FILE" .qmd)"
RENDERED_DOCX="$QMD_DIR/${QMD_STEM}.docx"

if [[ -z "$OUT_DIR" ]]; then
    OUT_DIR="$(pwd)/comparison_${QMD_STEM}"
fi
mkdir -p "$OUT_DIR"
OUT_DIR="$(cd "$OUT_DIR" && pwd)"

echo "================================================================================"
echo "🚀 BẮT ĐẦU QUY TRÌNH BIÊN DỊCH & SO SÁNH TRỰC QUAN"
echo "  - File QMD:       $QMD_FILE"
echo "  - File Mẫu:       $TEMPLATE_DOCX"
echo "  - Chế độ so sánh: $MODE"
echo "  - Thư mục xuất:   $OUT_DIR"
echo "  - Độ phân giải:   $DPI DPI"
if [[ -n "$ACTIVE_FILTER" ]]; then
    echo "  - Lua filter:     $ACTIVE_FILTER"
fi
if [[ -n "$THRESHOLD" ]]; then
    echo "  - Ngưỡng đạt:     $THRESHOLD%"
fi
if [[ -n "$POLISH_SCRIPT" ]]; then
    echo "  - Polish script:  $POLISH_SCRIPT"
fi
echo "================================================================================"

# ------------------------------------------------------------------------------
# BƯỚC 1: Quarto Render
# ------------------------------------------------------------------------------
echo ""
if [[ -n "$ACTIVE_FILTER" ]]; then
    echo "▶ [1/4] Biên dịch Quarto với Lua filter: quarto render $QMD_FILE --to docx --lua-filter $ACTIVE_FILTER..."
    quarto render "$QMD_FILE" --to docx --lua-filter "$ACTIVE_FILTER"
else
    echo "▶ [1/4] Biên dịch Quarto: quarto render $QMD_FILE --to docx..."
    quarto render "$QMD_FILE" --to docx
fi

if [[ ! -f "$RENDERED_DOCX" ]]; then
    echo "[ERROR] Không tìm thấy file docx sau khi render: $RENDERED_DOCX" >&2
    exit 1
fi
echo "  ✓ Đã tạo file: $RENDERED_DOCX"

# ------------------------------------------------------------------------------
# BƯỚC 2: Hậu xử lý Polish Script (nếu có)
# ------------------------------------------------------------------------------
if [[ -n "$POLISH_SCRIPT" ]]; then
    echo ""
    echo "▶ [2/4] Hậu xử lý định dạng với $POLISH_SCRIPT..."
    if [[ ! -f "$POLISH_SCRIPT" ]]; then
        echo "[ERROR] Polish script không tồn tại: $POLISH_SCRIPT" >&2
        exit 1
    fi
    if [[ -n "$DOC_TITLE" ]]; then
        "$PYTHON_BIN" "$POLISH_SCRIPT" "$RENDERED_DOCX" "$DOC_TITLE"
    else
        "$PYTHON_BIN" "$POLISH_SCRIPT" "$RENDERED_DOCX"
    fi
    echo "  ✓ Đã hậu xử lý xong $RENDERED_DOCX"
else
    echo ""
    echo "▶ [2/4] Bỏ qua bước hậu xử lý (không chỉ định --polish)."
fi

# ------------------------------------------------------------------------------
# BƯỚC 3: Chụp ảnh từng trang DOCX -> PNG
# ------------------------------------------------------------------------------
echo ""
echo "▶ [3/4] Chuyển đổi trang DOCX sang PNG..."
TEMPLATE_PAGES_DIR="$OUT_DIR/template_pages"
RENDERED_PAGES_DIR="$OUT_DIR/rendered_pages"

rm -rf "$TEMPLATE_PAGES_DIR" "$RENDERED_PAGES_DIR"
mkdir -p "$TEMPLATE_PAGES_DIR" "$RENDERED_PAGES_DIR"

echo "  - Chụp ảnh file mẫu gốc..."
"$PYTHON_BIN" "$SCRIPT_DIR/docx2png.py" "$TEMPLATE_DOCX" --out "$TEMPLATE_PAGES_DIR" --dpi "$DPI"

echo "  - Chụp ảnh file thành phẩm vừa render..."
"$PYTHON_BIN" "$SCRIPT_DIR/docx2png.py" "$RENDERED_DOCX" --out "$RENDERED_PAGES_DIR" --dpi "$DPI"

# ------------------------------------------------------------------------------
# BƯỚC 4: So sánh trực quan & Xuất báo cáo
# ------------------------------------------------------------------------------
echo ""
echo "▶ [4/4] So sánh trực quan thị giác giữa Mẫu và Thành phẩm..."
COMPARE_CMD=("$PYTHON_BIN" "$SCRIPT_DIR/compare_pages.py" "$TEMPLATE_PAGES_DIR" "$RENDERED_PAGES_DIR" --out "$OUT_DIR" --mode "$MODE")
if [[ -n "$THRESHOLD" ]]; then
    COMPARE_CMD+=(--threshold "$THRESHOLD")
fi

set +e
"${COMPARE_CMD[@]}"

COMPARE_EXIT_CODE=$?
set -e

echo ""
echo "================================================================================"
echo "📄 BÁO CÁO CHI TIẾT (report.md):"
echo "================================================================================"
if [[ -f "$OUT_DIR/report.md" ]]; then
    cat "$OUT_DIR/report.md"
fi
echo "================================================================================"

exit $COMPARE_EXIT_CODE
