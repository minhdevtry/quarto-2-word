"""
OpenXML Core Module for Quarto-to-Word Pipeline
================================================
A pure Python standard-library module (xml.etree.ElementTree + zipfile)
for manipulating, polishing, and transforming OpenXML (.docx) files.

Zero external dependencies: No lxml, No python-docx, No Pillow required here.
"""

import os
import re
import shutil
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

# ==============================================================================
# OpenXML Namespaces & Constants
# ==============================================================================

XML_NS = "http://www.w3.org/XML/1998/namespace"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
VML_NS = "urn:schemas-microsoft-com:vml"
W14_NS = "http://schemas.microsoft.com/office/word/2010/wordml"
W15_NS = "http://schemas.microsoft.com/office/word/2012/wordml"

CONTENT_TYPE_HEADER = "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"
CONTENT_TYPE_FOOTER = "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"
CONTENT_TYPE_DOCUMENT = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"

REL_TYPE_HEADER = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header"
REL_TYPE_FOOTER = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer"
REL_TYPE_IMAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
REL_TYPE_HYPERLINK = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"


def register_namespaces_for_target(target_path: Optional[str] = None):
    """
    Configure ElementTree namespace mapping based on target file path.
    Always preserves xml: namespace (http://www.w3.org/XML/1998/namespace) to prevent
    reserved namespace syntax errors (e.g. xmlns:ns5=...).
    """
    target_path = target_path or ""
    ET._namespace_map.clear()
    ET.register_namespace("xml", XML_NS)

    if target_path.endswith("[Content_Types].xml"):
        ET.register_namespace("", CT_NS)
    elif target_path.endswith(".rels"):
        ET.register_namespace("", REL_NS)
    else:
        ET.register_namespace("w", W_NS)
        ET.register_namespace("r", R_NS)
        ET.register_namespace("wp", WP_NS)
        ET.register_namespace("a", A_NS)
        ET.register_namespace("pic", PIC_NS)
        ET.register_namespace("m", M_NS)
        ET.register_namespace("v", VML_NS)
        ET.register_namespace("w14", W14_NS)
        ET.register_namespace("w15", W15_NS)


def serialize_xml(root: ET.Element, target_path: Optional[str] = None) -> bytes:
    """Serialize ElementTree Element to UTF-8 XML bytes with correct namespace prefixes."""
    register_namespaces_for_target(target_path)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


# Initialize default namespaces
register_namespaces_for_target()


# ==============================================================================
# Namespace Qualified Tag Helpers
# ==============================================================================

def w_tag(tag: str) -> str:
    """Return qualified tag for WordprocessingML namespace."""
    return f"{{{W_NS}}}{tag}"


def r_tag(tag: str) -> str:
    """Return qualified tag for Office Document Relationships namespace."""
    return f"{{{R_NS}}}{tag}"


def rel_tag(tag: str) -> str:
    """Return qualified tag for Package Relationships namespace."""
    return f"{{{REL_NS}}}{tag}"


def ct_tag(tag: str) -> str:
    """Return qualified tag for Package Content-Types namespace."""
    return f"{{{CT_NS}}}{tag}"


def wp_tag(tag: str) -> str:
    """Return qualified tag for WordprocessingDrawing namespace."""
    return f"{{{WP_NS}}}{tag}"


def a_tag(tag: str) -> str:
    """Return qualified tag for DrawingML Main namespace."""
    return f"{{{A_NS}}}{tag}"


def pic_tag(tag: str) -> str:
    """Return qualified tag for DrawingML Picture namespace."""
    return f"{{{PIC_NS}}}{tag}"


def m_tag(tag: str) -> str:
    """Return qualified tag for OMML Math namespace."""
    return f"{{{M_NS}}}{tag}"


# ==============================================================================
# Relationships (_rels) & Content-Types Management
# ==============================================================================

def _get_element_root(source: Union[ET.Element, ET.ElementTree, str, bytes, Path]) -> ET.Element:
    """Helper to convert various source types to an ET.Element."""
    if isinstance(source, ET.Element):
        return source
    if isinstance(source, ET.ElementTree):
        return source.getroot()
    if isinstance(source, (str, Path)) and os.path.exists(str(source)):
        tree = ET.parse(str(source))
        return tree.getroot()
    if isinstance(source, str):
        return ET.fromstring(source)
    if isinstance(source, bytes):
        return ET.fromstring(source.decode("utf-8"))
    raise ValueError(f"Unsupported XML source type: {type(source)}")


def allocate_safe_rel_id(rels_source: Union[ET.Element, ET.ElementTree, str, bytes, Path], prefix: str = "rId") -> str:
    """
    Safely allocate a new Relationship Id that does not collide with any existing Id.

    Scans all existing Relationship elements in the rels XML.
    Extracts all integer suffixes matching the given prefix (or general rId pattern)
    and returns '{prefix}{max_num + 1}'.
    """
    root = _get_element_root(rels_source)
    existing_ids = set()
    numbers = []

    for rel in root.findall(rel_tag("Relationship")):
        rel_id = rel.get("Id")
        if rel_id:
            existing_ids.add(rel_id)
            # Check match with prefix
            m = re.match(rf"^{re.escape(prefix)}(\d+)$", rel_id)
            if m:
                numbers.append(int(m.group(1)))
            else:
                # Also collect any general numeric suffix if prefix is rId
                m_gen = re.match(r"^rId.*?(\d+)$", rel_id)
                if m_gen and prefix == "rId":
                    numbers.append(int(m_gen.group(1)))

    next_num = max(numbers) + 1 if numbers else 1
    candidate = f"{prefix}{next_num}"
    
    # In case candidate collides with an arbitrarily named ID, increment until unique
    while candidate in existing_ids:
        next_num += 1
        candidate = f"{prefix}{next_num}"

    return candidate


def add_or_update_relationship(
    rels_source: Union[ET.Element, ET.ElementTree, str, bytes, Path],
    rel_type: str,
    target: str,
    rel_id: Optional[str] = None,
    target_mode: Optional[str] = None,
) -> str:
    """
    Add a new Relationship or return existing Relationship Id if already present.
    
    If rel_id is None and an exact match (rel_type and target) exists, returns existing Id.
    Otherwise allocates a safe Id and creates <Relationship Id=... Type=... Target=.../>.
    """
    root = _get_element_root(rels_source)

    # Check for existing match
    for rel in root.findall(rel_tag("Relationship")):
        if rel.get("Type") == rel_type and rel.get("Target") == target:
            if rel_id is None or rel.get("Id") == rel_id:
                return rel.get("Id", "")

    if rel_id is None:
        rel_id = allocate_safe_rel_id(root)

    rel_elem = ET.SubElement(root, rel_tag("Relationship"))
    rel_elem.set("Id", rel_id)
    rel_elem.set("Type", rel_type)
    rel_elem.set("Target", target)
    if target_mode:
        rel_elem.set("TargetMode", target_mode)

    return rel_id


def add_content_type_override(
    ct_source: Union[ET.Element, ET.ElementTree, str, bytes, Path],
    part_name: str,
    content_type: str,
) -> ET.Element:
    """
    Ensure [Content_Types].xml contains an <Override> element for part_name.
    Idempotent: updates ContentType if part_name exists, or adds new Override.
    """
    root = _get_element_root(ct_source)
    if not part_name.startswith("/"):
        part_name = "/" + part_name

    for override in root.findall(ct_tag("Override")):
        if override.get("PartName") == part_name:
            override.set("ContentType", content_type)
            return override

    override = ET.SubElement(root, ct_tag("Override"))
    override.set("PartName", part_name)
    override.set("ContentType", content_type)
    return override


def extract_media_from_docx(
    src_docx: Union[str, Path],
    dest_dir: Union[str, Path],
    pattern_prefixes: Optional[List[str]] = None,
) -> List[str]:
    """
    Extract media files from src_docx into dest_dir.
    If pattern_prefixes is given, only files whose names start with any prefix are extracted.
    Returns a list of extracted relative zip entry paths.
    """
    dest_dir = Path(dest_dir)
    extracted = []
    with zipfile.ZipFile(src_docx, "r") as zf:
        for name in zf.namelist():
            if not name.startswith("word/media/"):
                continue
            if pattern_prefixes:
                if not any(name.startswith(pref) for pref in pattern_prefixes):
                    continue
            dest_path = dest_dir / name
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with open(dest_path, "wb") as f:
                f.write(zf.read(name))
            extracted.append(name)
    return extracted


# ==============================================================================
# DOCX Package Compression & Context Manager
# ==============================================================================

def unpack_docx(docx_path: Union[str, Path], dest_dir: Union[str, Path]):
    """Unpack all files from a docx archive to dest_dir."""
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(docx_path, "r") as zf:
        zf.extractall(dest_dir)


def pack_docx(src_dir: Union[str, Path], output_docx_path: Union[str, Path]):
    """Pack directory contents into a docx file using ZIP_DEFLATED and POSIX paths."""
    src_dir = Path(src_dir)
    output_docx_path = Path(output_docx_path)
    output_docx_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_docx_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root_dir, _, files in os.walk(src_dir):
            for file in files:
                full_path = os.path.join(root_dir, file)
                rel_path = os.path.relpath(full_path, src_dir).replace("\\", "/")
                zf.write(full_path, rel_path)


class DocxPackage:
    """Helper wrapper around an unpacked DOCX directory."""

    def __init__(self, directory: Union[str, Path]):
        self.directory = Path(directory)

    def get_path(self, rel_path: str) -> Path:
        return self.directory / rel_path

    def exists(self, rel_path: str) -> bool:
        return self.get_path(rel_path).exists()

    def read_xml(self, rel_path: str) -> ET.Element:
        """Parse XML file from package and return root Element."""
        file_path = self.get_path(rel_path)
        tree = ET.parse(str(file_path))
        return tree.getroot()

    def write_xml(self, rel_path: str, root_or_content: Union[ET.Element, str, bytes]):
        """Write XML back to package with clean namespace prefixes."""
        file_path = self.get_path(rel_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(root_or_content, ET.Element):
            xml_bytes = serialize_xml(root_or_content, rel_path)
            with open(file_path, "wb") as f:
                f.write(xml_bytes)
        elif isinstance(root_or_content, str):
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(root_or_content)
        elif isinstance(root_or_content, bytes):
            with open(file_path, "wb") as f:
                f.write(root_or_content)

    def read_text(self, rel_path: str, encoding: str = "utf-8") -> str:
        with open(self.get_path(rel_path), "r", encoding=encoding) as f:
            return f.read()

    def write_text(self, rel_path: str, content: str, encoding: str = "utf-8"):
        file_path = self.get_path(rel_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding=encoding) as f:
            f.write(content)

    def add_relationship(
        self,
        rels_rel_path: str,
        rel_type: str,
        target: str,
        rel_id: Optional[str] = None,
        target_mode: Optional[str] = None,
    ) -> str:
        """Add relationship to a specific .rels file inside the package."""
        if not self.exists(rels_rel_path):
            root = ET.Element(rel_tag("Relationships"))
        else:
            root = self.read_xml(rels_rel_path)
        assigned_id = add_or_update_relationship(
            root, rel_type=rel_type, target=target, rel_id=rel_id, target_mode=target_mode
        )
        self.write_xml(rels_rel_path, root)
        return assigned_id

    def add_content_type_override(self, part_name: str, content_type: str):
        """Add Override to [Content_Types].xml."""
        ct_path = "[Content_Types].xml"
        if not self.exists(ct_path):
            root = ET.Element(ct_tag("Types"))
        else:
            root = self.read_xml(ct_path)
        add_content_type_override(root, part_name, content_type)
        self.write_xml(ct_path, root)


@contextmanager
def docx_context(docx_path: Union[str, Path], output_docx_path: Optional[Union[str, Path]] = None):
    """
    Context manager for safely modifying a DOCX file in a temporary workspace.
    Automatically handles extraction, wraps in DocxPackage, and re-packs on exit.
    """
    docx_path = Path(docx_path)
    out_path = Path(output_docx_path) if output_docx_path else docx_path
    temp_dir = Path(tempfile.mkdtemp(prefix="docx_ctx_"))
    try:
        unpack_docx(docx_path, temp_dir)
        pkg = DocxPackage(temp_dir)
        yield pkg
        pack_docx(temp_dir, out_path)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


# ==============================================================================
# Table, Grid, Borders & Margin Helpers
# ==============================================================================

def get_or_create_subelement(parent: ET.Element, tag: str, insert_at: Optional[int] = None) -> ET.Element:
    """Find child element by tag or create and append/insert if not found."""
    elem = parent.find(tag)
    if elem is None:
        if insert_at is not None and 0 <= insert_at < len(parent):
            elem = ET.Element(tag)
            parent.insert(insert_at, elem)
        else:
            elem = ET.SubElement(parent, tag)
    return elem


def set_table_width(tbl: ET.Element, width_dxa: Union[int, str] = 9070, jc: str = "center"):
    """Set table alignment and width in twips (dxa)."""
    tblPr = get_or_create_subelement(tbl, w_tag("tblPr"), insert_at=0)
    
    jc_elem = get_or_create_subelement(tblPr, w_tag("jc"))
    jc_elem.set(w_tag("val"), jc)

    tblW = get_or_create_subelement(tblPr, w_tag("tblW"))
    tblW.set(w_tag("w"), str(width_dxa))
    tblW.set(w_tag("type"), "dxa")


def set_table_margins(
    tbl: ET.Element,
    top: Union[int, str] = "80",
    bottom: Union[int, str] = "80",
    left: Union[int, str] = "40",
    right: Union[int, str] = "40",
):
    """Set default table cell margins (tblCellMar)."""
    tblPr = get_or_create_subelement(tbl, w_tag("tblPr"), insert_at=0)
    tblCellMar = get_or_create_subelement(tblPr, w_tag("tblCellMar"))
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        m = get_or_create_subelement(tblCellMar, w_tag(side))
        m.set(w_tag("w"), str(val))
        m.set(w_tag("type"), "dxa")


def set_table_borders(
    tbl: ET.Element,
    top: Optional[Dict[str, str]] = None,
    bottom: Optional[Dict[str, str]] = None,
    left: Optional[Dict[str, str]] = None,
    right: Optional[Dict[str, str]] = None,
    insideH: Optional[Dict[str, str]] = None,
    insideV: Optional[Dict[str, str]] = None,
):
    """
    Set custom borders on table.
    Border specification dict format: {'val': 'single', 'sz': '12', 'space': '0', 'color': '000000'}
    or {'val': 'none'}.
    """
    tblPr = get_or_create_subelement(tbl, w_tag("tblPr"), insert_at=0)
    tblBorders = get_or_create_subelement(tblPr, w_tag("tblBorders"))

    border_map = {
        "top": top,
        "bottom": bottom,
        "left": left,
        "right": right,
        "insideH": insideH,
        "insideV": insideV,
    }

    for side, spec in border_map.items():
        if spec is not None:
            b = get_or_create_subelement(tblBorders, w_tag(side))
            for k, v in spec.items():
                b.set(w_tag(k) if not k.startswith("{") else k, str(v))


def set_booktabs_borders(
    tbl: ET.Element,
    top_sz: str = "12",
    bottom_sz: str = "12",
    inside_h_sz: str = "4",
    top_color: str = "000000",
    bottom_color: str = "000000",
    inside_h_color: str = "E5E7EB",
):
    """Apply academic Booktabs styling: 1.5pt top/bottom, 0.5pt inside horizontal, no vertical."""
    set_table_borders(
        tbl,
        top={"val": "single", "sz": top_sz, "space": "0", "color": top_color},
        bottom={"val": "single", "sz": bottom_sz, "space": "0", "color": bottom_color},
        insideH={"val": "single", "sz": inside_h_sz, "space": "0", "color": inside_h_color},
        left={"val": "none"},
        right={"val": "none"},
        insideV={"val": "none"},
    )


def clear_table_borders(tbl: ET.Element):
    """Remove all borders from table (set all sides to none)."""
    set_table_borders(
        tbl,
        top={"val": "none"},
        bottom={"val": "none"},
        left={"val": "none"},
        right={"val": "none"},
        insideH={"val": "none"},
        insideV={"val": "none"},
    )


def set_column_widths(tbl: ET.Element, col_widths: List[Union[int, str]]):
    """Set table gridCol elements in tblGrid."""
    tblGrid = get_or_create_subelement(tbl, w_tag("tblGrid"))
    # Clear existing columns
    for child in list(tblGrid.findall(w_tag("gridCol"))):
        tblGrid.remove(child)

    for width in col_widths:
        gc = ET.SubElement(tblGrid, w_tag("gridCol"))
        gc.set(w_tag("w"), str(width))


def set_row_cant_split(tr: ET.Element, cant_split: bool = True):
    """Ensure row has w:cantSplit in w:trPr."""
    trPr = get_or_create_subelement(tr, w_tag("trPr"), insert_at=0)
    elem = trPr.find(w_tag("cantSplit"))
    if cant_split and elem is None:
        ET.SubElement(trPr, w_tag("cantSplit"))
    elif not cant_split and elem is not None:
        trPr.remove(elem)


def set_row_header(tr: ET.Element, is_header: bool = True):
    """Ensure row has w:tblHeader in w:trPr to repeat on new pages."""
    trPr = get_or_create_subelement(tr, w_tag("trPr"), insert_at=0)
    elem = trPr.find(w_tag("tblHeader"))
    if is_header and elem is None:
        ET.SubElement(trPr, w_tag("tblHeader"))
    elif not is_header and elem is not None:
        trPr.remove(elem)


def set_cell_width(tc: ET.Element, width_dxa: Union[int, str]):
    """Set cell width in twips."""
    tcPr = get_or_create_subelement(tc, w_tag("tcPr"), insert_at=0)
    tcW = get_or_create_subelement(tcPr, w_tag("tcW"))
    tcW.set(w_tag("type"), "dxa")
    tcW.set(w_tag("w"), str(width_dxa))


def set_cell_shading(tc: ET.Element, fill_hex: str, val: str = "clear", color: str = "auto"):
    """Set cell background shading (e.g. fill_hex='F9FAFB')."""
    tcPr = get_or_create_subelement(tc, w_tag("tcPr"), insert_at=0)
    shd = get_or_create_subelement(tcPr, w_tag("shd"))
    shd.set(w_tag("val"), val)
    shd.set(w_tag("color"), color)
    shd.set(w_tag("fill"), fill_hex.replace("#", "").upper())


def remove_cell_shading(tc: ET.Element):
    """Remove background shading from cell if present."""
    tcPr = tc.find(w_tag("tcPr"))
    if tcPr is not None:
        shd = tcPr.find(w_tag("shd"))
        if shd is not None:
            tcPr.remove(shd)


def set_cell_margins(
    tc: ET.Element,
    top: Optional[Union[int, str]] = None,
    bottom: Optional[Union[int, str]] = None,
    left: Optional[Union[int, str]] = None,
    right: Optional[Union[int, str]] = None,
):
    """Set cell-specific padding margins (tcMar)."""
    tcPr = get_or_create_subelement(tc, w_tag("tcPr"), insert_at=0)
    tcMar = get_or_create_subelement(tcPr, w_tag("tcMar"))
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        if val is not None:
            m = get_or_create_subelement(tcMar, w_tag(side))
            m.set(w_tag("w"), str(val))
            m.set(w_tag("type"), "dxa")


# ==============================================================================
# Paragraph & Run Formatting Helpers
# ==============================================================================

def set_paragraph_spacing(
    p: ET.Element,
    before: Optional[Union[int, str]] = None,
    after: Optional[Union[int, str]] = None,
    line: Optional[Union[int, str]] = None,
    line_rule: str = "auto",
):
    """Set paragraph spacing before/after and line height in twips."""
    pPr = get_or_create_subelement(p, w_tag("pPr"), insert_at=0)
    sp = get_or_create_subelement(pPr, w_tag("spacing"))
    if before is not None:
        sp.set(w_tag("before"), str(before))
    if after is not None:
        sp.set(w_tag("after"), str(after))
    if line is not None:
        sp.set(w_tag("line"), str(line))
        sp.set(w_tag("lineRule"), line_rule)


def set_paragraph_alignment(p: ET.Element, jc: str = "left"):
    """Set paragraph alignment (left, center, right, both/justified)."""
    pPr = get_or_create_subelement(p, w_tag("pPr"), insert_at=0)
    jc_elem = get_or_create_subelement(pPr, w_tag("jc"))
    jc_elem.set(w_tag("val"), jc)


def remove_paragraph_indent(p: ET.Element):
    """Remove w:ind element from paragraph properties."""
    pPr = p.find(w_tag("pPr"))
    if pPr is not None:
        ind = pPr.find(w_tag("ind"))
        if ind is not None:
            pPr.remove(ind)


def set_run_font_and_size(
    r: ET.Element,
    font_name: Optional[str] = None,
    sz: Optional[Union[int, str]] = None,
    sz_cs: Optional[Union[int, str]] = None,
    color: Optional[str] = None,
    bold: Optional[bool] = None,
    italic: Optional[bool] = None,
):
    """Set font family, size (in half-points), color, and bold/italic style on run."""
    rPr = get_or_create_subelement(r, w_tag("rPr"), insert_at=0)

    if font_name is not None:
        rFonts = get_or_create_subelement(rPr, w_tag("rFonts"))
        rFonts.set(w_tag("ascii"), font_name)
        rFonts.set(w_tag("hAnsi"), font_name)
        rFonts.set(w_tag("cs"), font_name)

    if bold is not None:
        b_elem = rPr.find(w_tag("b"))
        if bold and b_elem is None:
            ET.SubElement(rPr, w_tag("b"))
        elif not bold and b_elem is not None:
            rPr.remove(b_elem)

    if italic is not None:
        i_elem = rPr.find(w_tag("i"))
        if italic and i_elem is None:
            ET.SubElement(rPr, w_tag("i"))
        elif not italic and i_elem is not None:
            rPr.remove(i_elem)

    if color is not None:
        color_elem = get_or_create_subelement(rPr, w_tag("color"))
        color_elem.set(w_tag("val"), color.replace("#", "").upper())

    if sz is not None:
        sz_elem = get_or_create_subelement(rPr, w_tag("sz"))
        sz_elem.set(w_tag("val"), str(sz))

    if sz_cs is not None:
        sz_cs_elem = get_or_create_subelement(rPr, w_tag("szCs"))
        sz_cs_elem.set(w_tag("val"), str(sz_cs))


# ==============================================================================
# Section, Header & Footer Utilities
# ==============================================================================

def set_section_margins(
    sectPr: ET.Element,
    top: Union[int, str] = 1134,
    bottom: Union[int, str] = 1134,
    left: Union[int, str] = 1134,
    right: Union[int, str] = 1134,
    header: Union[int, str] = 403,
    footer: Union[int, str] = 403,
):
    """Set section page margins (pgMar) in twips."""
    pgMar = get_or_create_subelement(sectPr, w_tag("pgMar"))
    pgMar.set(w_tag("top"), str(top))
    pgMar.set(w_tag("bottom"), str(bottom))
    pgMar.set(w_tag("left"), str(left))
    pgMar.set(w_tag("right"), str(right))
    pgMar.set(w_tag("header"), str(header))
    pgMar.set(w_tag("footer"), str(footer))


def attach_header_footer_to_section(
    sectPr: ET.Element,
    header_rid: Optional[str] = None,
    footer_rid: Optional[str] = None,
    header_type: str = "default",
    footer_type: str = "default",
):
    """Attach headerReference and footerReference to a sectPr element."""
    if header_rid:
        for h in list(sectPr.findall(w_tag("headerReference"))):
            if h.get(w_tag("type")) == header_type:
                sectPr.remove(h)
        hRef = ET.Element(w_tag("headerReference"))
        hRef.set(w_tag("type"), header_type)
        hRef.set(r_tag("id"), header_rid)
        sectPr.insert(0, hRef)

    if footer_rid:
        for f in list(sectPr.findall(w_tag("footerReference"))):
            if f.get(w_tag("type")) == footer_type:
                sectPr.remove(f)
        fRef = ET.Element(w_tag("footerReference"))
        fRef.set(w_tag("type"), footer_type)
        fRef.set(r_tag("id"), footer_rid)
        # Insert after headerReference if present
        idx = 1 if header_rid else 0
        sectPr.insert(idx, fRef)


def inject_header_footer_parts(
    temp_dir: Union[str, Path],
    header_xml: Optional[str] = None,
    footer_xml: Optional[str] = None,
    header_rels: Optional[str] = None,
    footer_rels: Optional[str] = None,
    header_part_name: str = "header1.xml",
    footer_part_name: str = "footer1.xml",
) -> Dict[str, Optional[str]]:
    """
    Inject header and footer XML parts, their relationship files,
    register them in document.xml.rels with safe rIds, and register ContentTypes.
    
    Returns a dictionary: {'header_rid': str, 'footer_rid': str}
    """
    temp_dir = Path(temp_dir)
    pkg = DocxPackage(temp_dir)
    res: Dict[str, Optional[str]] = {"header_rid": None, "footer_rid": None}

    # 1. Write header XML and rels
    if header_xml:
        pkg.write_text(f"word/{header_part_name}", header_xml)
        if header_rels:
            pkg.write_text(f"word/_rels/{header_part_name}.rels", header_rels)
        header_rid = pkg.add_relationship(
            "word/_rels/document.xml.rels",
            rel_type=REL_TYPE_HEADER,
            target=header_part_name,
        )
        pkg.add_content_type_override(f"/word/{header_part_name}", CONTENT_TYPE_HEADER)
        res["header_rid"] = header_rid

    # 2. Write footer XML and rels
    if footer_xml:
        pkg.write_text(f"word/{footer_part_name}", footer_xml)
        if footer_rels:
            pkg.write_text(f"word/_rels/{footer_part_name}.rels", footer_rels)
        footer_rid = pkg.add_relationship(
            "word/_rels/document.xml.rels",
            rel_type=REL_TYPE_FOOTER,
            target=footer_part_name,
        )
        pkg.add_content_type_override(f"/word/{footer_part_name}", CONTENT_TYPE_FOOTER)
        res["footer_rid"] = footer_rid

    return res
