import os
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import openxml_core


class TestOpenXMLCore(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_openxml_core_")

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_namespace_tags(self):
        self.assertEqual(openxml_core.w_tag("p"), f"{{{openxml_core.W_NS}}}p")
        self.assertEqual(openxml_core.r_tag("id"), f"{{{openxml_core.R_NS}}}id")
        self.assertEqual(openxml_core.rel_tag("Relationship"), f"{{{openxml_core.REL_NS}}}Relationship")
        self.assertEqual(openxml_core.ct_tag("Override"), f"{{{openxml_core.CT_NS}}}Override")
        self.assertEqual(openxml_core.wp_tag("inline"), f"{{{openxml_core.WP_NS}}}inline")
        self.assertEqual(openxml_core.a_tag("graphic"), f"{{{openxml_core.A_NS}}}graphic")
        self.assertEqual(openxml_core.pic_tag("pic"), f"{{{openxml_core.PIC_NS}}}pic")
        self.assertEqual(openxml_core.m_tag("oMath"), f"{{{openxml_core.M_NS}}}oMath")

    def test_allocate_safe_rel_id_empty(self):
        rels_xml = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>'
        root = ET.fromstring(rels_xml)
        new_id = openxml_core.allocate_safe_rel_id(root)
        self.assertEqual(new_id, "rId1")

    def test_allocate_safe_rel_id_consecutive(self):
        rels_xml = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
            <Relationship Id="rId1" Type="type1" Target="t1"/>
            <Relationship Id="rId2" Type="type2" Target="t2"/>
        </Relationships>'''
        root = ET.fromstring(rels_xml)
        new_id = openxml_core.allocate_safe_rel_id(root)
        self.assertEqual(new_id, "rId3")

    def test_allocate_safe_rel_id_non_consecutive_and_mixed(self):
        rels_xml = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
            <Relationship Id="rId1" Type="type1" Target="t1"/>
            <Relationship Id="rId5" Type="type2" Target="t2"/>
            <Relationship Id="rIdHeader1" Type="type3" Target="t3"/>
        </Relationships>'''
        root = ET.fromstring(rels_xml)
        new_id = openxml_core.allocate_safe_rel_id(root)
        # Must be strictly greater than max existing id number (5)
        self.assertEqual(new_id, "rId6")

    def test_allocate_safe_rel_id_with_prefix(self):
        rels_xml = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
            <Relationship Id="rId1" Type="type1" Target="t1"/>
            <Relationship Id="rIdHeader1" Type="type2" Target="t2"/>
        </Relationships>'''
        root = ET.fromstring(rels_xml)
        new_id = openxml_core.allocate_safe_rel_id(root, prefix="rIdHeader")
        self.assertEqual(new_id, "rIdHeader2")

    def test_add_or_update_relationship(self):
        rels_xml = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>'
        root = ET.fromstring(rels_xml)
        rel_id = openxml_core.add_or_update_relationship(
            root,
            rel_type=openxml_core.REL_TYPE_HEADER,
            target="header1.xml"
        )
        self.assertEqual(rel_id, "rId1")
        rel_elem = root.find(openxml_core.rel_tag("Relationship"))
        self.assertIsNotNone(rel_elem)
        self.assertEqual(rel_elem.get("Id"), "rId1")
        self.assertEqual(rel_elem.get("Target"), "header1.xml")

        # Idempotence: adding same target with same type does not duplicate
        rel_id_2 = openxml_core.add_or_update_relationship(
            root,
            rel_type=openxml_core.REL_TYPE_HEADER,
            target="header1.xml"
        )
        self.assertEqual(rel_id_2, "rId1")
        self.assertEqual(len(list(root)), 1)

    def test_add_content_type_override(self):
        ct_xml = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"></Types>'
        root = ET.fromstring(ct_xml)
        openxml_core.add_content_type_override(
            root,
            part_name="/word/header1.xml",
            content_type=openxml_core.CONTENT_TYPE_HEADER
        )
        overrides = root.findall(openxml_core.ct_tag("Override"))
        self.assertEqual(len(overrides), 1)
        self.assertEqual(overrides[0].get("PartName"), "/word/header1.xml")
        self.assertEqual(overrides[0].get("ContentType"), openxml_core.CONTENT_TYPE_HEADER)

        # Idempotence
        openxml_core.add_content_type_override(
            root,
            part_name="/word/header1.xml",
            content_type=openxml_core.CONTENT_TYPE_HEADER
        )
        self.assertEqual(len(root.findall(openxml_core.ct_tag("Override"))), 1)

    def test_table_helpers(self):
        tbl = ET.Element(openxml_core.w_tag("tbl"))
        openxml_core.set_table_width(tbl, width_dxa=9070, jc="center")
        tblPr = tbl.find(openxml_core.w_tag("tblPr"))
        self.assertIsNotNone(tblPr)
        tblW = tblPr.find(openxml_core.w_tag("tblW"))
        self.assertEqual(tblW.get(openxml_core.w_tag("w")), "9070")
        jc = tblPr.find(openxml_core.w_tag("jc"))
        self.assertEqual(jc.get(openxml_core.w_tag("val")), "center")

        openxml_core.set_booktabs_borders(tbl)
        tblBorders = tblPr.find(openxml_core.w_tag("tblBorders"))
        self.assertIsNotNone(tblBorders)
        top = tblBorders.find(openxml_core.w_tag("top"))
        self.assertEqual(top.get(openxml_core.w_tag("sz")), "12")
        self.assertEqual(top.get(openxml_core.w_tag("color")), "000000")
        left = tblBorders.find(openxml_core.w_tag("left"))
        self.assertEqual(left.get(openxml_core.w_tag("val")), "none")

        openxml_core.clear_table_borders(tbl)
        top_cleared = tblBorders.find(openxml_core.w_tag("top"))
        self.assertEqual(top_cleared.get(openxml_core.w_tag("val")), "none")

        openxml_core.set_table_margins(tbl, top=80, bottom=80, left=40, right=40)
        tblCellMar = tblPr.find(openxml_core.w_tag("tblCellMar"))
        self.assertIsNotNone(tblCellMar)
        top_mar = tblCellMar.find(openxml_core.w_tag("top"))
        self.assertEqual(top_mar.get(openxml_core.w_tag("w")), "80")

        openxml_core.set_column_widths(tbl, ["3000", "2000", "4070"])
        tblGrid = tbl.find(openxml_core.w_tag("tblGrid"))
        self.assertIsNotNone(tblGrid)
        cols = tblGrid.findall(openxml_core.w_tag("gridCol"))
        self.assertEqual(len(cols), 3)
        self.assertEqual(cols[0].get(openxml_core.w_tag("w")), "3000")

    def test_row_and_cell_helpers(self):
        tr = ET.Element(openxml_core.w_tag("tr"))
        openxml_core.set_row_cant_split(tr)
        openxml_core.set_row_header(tr)
        trPr = tr.find(openxml_core.w_tag("trPr"))
        self.assertIsNotNone(trPr.find(openxml_core.w_tag("cantSplit")))
        self.assertIsNotNone(trPr.find(openxml_core.w_tag("tblHeader")))

        tc = ET.Element(openxml_core.w_tag("tc"))
        openxml_core.set_cell_width(tc, 3000)
        openxml_core.set_cell_shading(tc, fill_hex="F9FAFB")
        openxml_core.set_cell_margins(tc, top=100, bottom=100, left=140, right=140)

        tcPr = tc.find(openxml_core.w_tag("tcPr"))
        tcW = tcPr.find(openxml_core.w_tag("tcW"))
        self.assertEqual(tcW.get(openxml_core.w_tag("w")), "3000")
        shd = tcPr.find(openxml_core.w_tag("shd"))
        self.assertEqual(shd.get(openxml_core.w_tag("fill")), "F9FAFB")
        tcMar = tcPr.find(openxml_core.w_tag("tcMar"))
        self.assertEqual(tcMar.find(openxml_core.w_tag("left")).get(openxml_core.w_tag("w")), "140")

        openxml_core.remove_cell_shading(tc)
        self.assertIsNone(tcPr.find(openxml_core.w_tag("shd")))

    def test_paragraph_and_run_helpers(self):
        p = ET.Element(openxml_core.w_tag("p"))
        openxml_core.set_paragraph_spacing(p, before="40", after="40", line="260", line_rule="auto")
        openxml_core.set_paragraph_alignment(p, "center")

        pPr = p.find(openxml_core.w_tag("pPr"))
        sp = pPr.find(openxml_core.w_tag("spacing"))
        self.assertEqual(sp.get(openxml_core.w_tag("before")), "40")
        self.assertEqual(sp.get(openxml_core.w_tag("line")), "260")
        jc = pPr.find(openxml_core.w_tag("jc"))
        self.assertEqual(jc.get(openxml_core.w_tag("val")), "center")

        # Test indent removal
        ind = ET.SubElement(pPr, openxml_core.w_tag("ind"))
        ind.set(openxml_core.w_tag("left"), "720")
        openxml_core.remove_paragraph_indent(p)
        self.assertIsNone(pPr.find(openxml_core.w_tag("ind")))

        # Test run styling
        r = ET.SubElement(p, openxml_core.w_tag("r"))
        openxml_core.set_run_font_and_size(r, font_name="Times New Roman", sz="20", color="000000", bold=True, italic=True)
        rPr = r.find(openxml_core.w_tag("rPr"))
        rFonts = rPr.find(openxml_core.w_tag("rFonts"))
        self.assertEqual(rFonts.get(openxml_core.w_tag("ascii")), "Times New Roman")
        sz = rPr.find(openxml_core.w_tag("sz"))
        self.assertEqual(sz.get(openxml_core.w_tag("val")), "20")
        color = rPr.find(openxml_core.w_tag("color"))
        self.assertEqual(color.get(openxml_core.w_tag("val")), "000000")
        self.assertIsNotNone(rPr.find(openxml_core.w_tag("b")))
        self.assertIsNotNone(rPr.find(openxml_core.w_tag("i")))

    def test_section_and_header_footer_attachment(self):
        sectPr = ET.Element(openxml_core.w_tag("sectPr"))
        openxml_core.set_section_margins(sectPr, top=1134, bottom=1134, left=1134, right=1134, header=403, footer=403)
        pgMar = sectPr.find(openxml_core.w_tag("pgMar"))
        self.assertEqual(pgMar.get(openxml_core.w_tag("top")), "1134")
        self.assertEqual(pgMar.get(openxml_core.w_tag("header")), "403")

        openxml_core.attach_header_footer_to_section(sectPr, header_rid="rId5", footer_rid="rId6")
        hRef = sectPr.find(openxml_core.w_tag("headerReference"))
        self.assertIsNotNone(hRef)
        self.assertEqual(hRef.get(openxml_core.r_tag("id")), "rId5")
        fRef = sectPr.find(openxml_core.w_tag("footerReference"))
        self.assertIsNotNone(fRef)
        self.assertEqual(fRef.get(openxml_core.r_tag("id")), "rId6")

    def test_extract_media_from_docx(self):
        sample_docx = os.path.join(self.test_dir, "media_sample.docx")
        with zipfile.ZipFile(sample_docx, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("word/media/image1.png", b"fake image 1")
            zf.writestr("word/media/image2.png", b"fake image 2")
            zf.writestr("word/media/icon.png", b"fake icon")
            zf.writestr("word/document.xml", b"<w:document/>")

        dest_dir = os.path.join(self.test_dir, "extracted_media")
        extracted = openxml_core.extract_media_from_docx(
            sample_docx, dest_dir, pattern_prefixes=["word/media/image"]
        )
        self.assertEqual(len(extracted), 2)
        self.assertTrue(os.path.exists(os.path.join(dest_dir, "word", "media", "image1.png")))
        self.assertTrue(os.path.exists(os.path.join(dest_dir, "word", "media", "image2.png")))
        self.assertFalse(os.path.exists(os.path.join(dest_dir, "word", "media", "icon.png")))

    def test_inject_header_footer_parts(self):
        pkg_dir = os.path.join(self.test_dir, "pkg")
        os.makedirs(os.path.join(pkg_dir, "word", "_rels"), exist_ok=True)
        with open(os.path.join(pkg_dir, "[Content_Types].xml"), "w", encoding="utf-8") as f:
            f.write('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        with open(os.path.join(pkg_dir, "word", "_rels", "document.xml.rels"), "w", encoding="utf-8") as f:
            f.write('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')

        res = openxml_core.inject_header_footer_parts(
            pkg_dir,
            header_xml="<w:hdr><w:p/></w:hdr>",
            footer_xml="<w:ftr><w:p/></w:ftr>",
            header_rels='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>',
            footer_rels='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>',
        )

        self.assertEqual(res["header_rid"], "rId1")
        self.assertEqual(res["footer_rid"], "rId2")
        self.assertTrue(os.path.exists(os.path.join(pkg_dir, "word", "header1.xml")))
        self.assertTrue(os.path.exists(os.path.join(pkg_dir, "word", "footer1.xml")))
        self.assertTrue(os.path.exists(os.path.join(pkg_dir, "word", "_rels", "header1.xml.rels")))

    def test_pack_and_unpack_docx(self):
        sample_docx_path = os.path.join(self.test_dir, "sample.docx")
        with zipfile.ZipFile(sample_docx_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
            zf.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body/></w:document>')

        unpacked_dir = os.path.join(self.test_dir, "unpacked")
        openxml_core.unpack_docx(sample_docx_path, unpacked_dir)
        self.assertTrue(os.path.exists(os.path.join(unpacked_dir, "word", "document.xml")))

        repacked_docx_path = os.path.join(self.test_dir, "repacked.docx")
        openxml_core.pack_docx(unpacked_dir, repacked_docx_path)
        self.assertTrue(os.path.exists(repacked_docx_path))

        with zipfile.ZipFile(repacked_docx_path, "r") as zf:
            self.assertIn("word/document.xml", zf.namelist())
            self.assertIn("[Content_Types].xml", zf.namelist())

    def test_docx_context_manager(self):
        sample_docx_path = os.path.join(self.test_dir, "context_test.docx")
        with zipfile.ZipFile(sample_docx_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
            zf.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Hello</w:t></w:r></w:p></w:body></w:document>')

        with openxml_core.docx_context(sample_docx_path) as ctx:
            doc_xml = ctx.read_xml("word/document.xml")
            body = doc_xml.find(openxml_core.w_tag("body"))
            p = ET.SubElement(body, openxml_core.w_tag("p"))
            r = ET.SubElement(p, openxml_core.w_tag("r"))
            t = ET.SubElement(r, openxml_core.w_tag("t"))
            t.text = "World"
            ctx.write_xml("word/document.xml", doc_xml)

        # Verify modifications persisted
        with openxml_core.docx_context(sample_docx_path) as ctx:
            doc_xml = ctx.read_xml("word/document.xml")
            texts = [elem.text for elem in doc_xml.iter(openxml_core.w_tag("t"))]
            self.assertIn("Hello", texts)
            self.assertIn("World", texts)


if __name__ == "__main__":
    unittest.main()
