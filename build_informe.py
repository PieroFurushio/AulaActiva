"""Genera el informe gerencial en DOCX a partir de informe_gerencial.md."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
MD = ROOT / "informe_gerencial.md"
OUT = ROOT / "informe_gerencial.docx"

NAVY = RGBColor(0x0B, 0x1F, 0x33)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
SLATE = RGBColor(0x5C, 0x6B, 0x7A)
LIGHT = "F2F6F8"
HEADER_FILL = "0B1F33"


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tc_pr.append(shd)


def set_cell_margins(cell, top=45, bottom=45, left=70, right=70) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_runs(paragraph, text: str, size: float = 9.0, color: RGBColor | None = None) -> None:
    """Renderiza **negritas** dentro de un párrafo."""
    parts = re.split(r"(\*\*.+?\*\*)", text)
    for part in parts:
        if not part:
            continue
        bold = part.startswith("**") and part.endswith("**")
        run = paragraph.add_run(part[2:-2] if bold else part)
        run.bold = bold
        run.font.size = Pt(size)
        run.font.name = "Calibri"
        run.font.color.rgb = color or RGBColor(0x1F, 0x2A, 0x37)


def add_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(11)
    run.font.name = "Calibri"
    run.font.color.rgb = TEAL
    # línea inferior fina
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "D9E2EC")
    pbdr.append(bottom)
    pPr.append(pbdr)


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.first_line_indent = Cm(-0.25)
    add_runs(p, text, size=8.8)


def add_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    n_cols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=n_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = True
    widths = None
    if n_cols == 3:
        widths = [Cm(5.7), Cm(5.7), Cm(5.7)]
    elif n_cols == 4:
        widths = [Cm(4.6), Cm(3.2), Cm(4.6), Cm(4.7)]
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            add_runs(p, value, size=7.8, color=RGBColor(0xFF, 0xFF, 0xFF) if r_idx == 0 else None)
            if r_idx == 0:
                for run in p.runs:
                    run.bold = True
                shade_cell(cell, HEADER_FILL)
            elif r_idx % 2 == 0:
                shade_cell(cell, LIGHT)
            set_cell_margins(cell)
            if widths:
                cell.width = widths[c_idx]
    # repetir encabezado si cruza páginas
    tr = table.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_meta_line(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    run.font.size = Pt(8)
    run.font.color.rgb = SLATE


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("AulaActiva · Bloque 7   |   ")
    run.font.size = Pt(7.5)
    run.font.color.rgb = SLATE
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)
    run2 = p.add_run(" de ")
    run2.font.size = Pt(7.5)
    run2.font.color.rgb = SLATE
    fld2 = OxmlElement("w:fldSimple")
    fld2.set(qn("w:instr"), "NUMPAGES")
    r2 = OxmlElement("w:r")
    t2 = OxmlElement("w:t")
    t2.text = "2"
    r2.append(t2)
    fld2.append(r2)
    p._p.append(fld2)


def parse_table(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    rows: list[list[str]] = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        line = lines[i].strip().strip("|")
        cells = [c.strip() for c in line.split("|")]
        if not all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
            rows.append(cells)
        i += 1
    return rows, i


def build() -> None:
    md = MD.read_text(encoding="utf-8").splitlines()
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Cm(1.25)
    section.bottom_margin = Cm(1.2)
    section.left_margin = Cm(1.55)
    section.right_margin = Cm(1.55)
    add_page_number_footer(section)

    # Encabezado
    header = section.header
    hp = header.paragraphs[0]
    hp.paragraph_format.space_after = Pt(2)
    hr = hp.add_run("AULACTIVA  ·  INFORME GERENCIAL")
    hr.bold = True
    hr.font.size = Pt(7.5)
    hr.font.color.rgb = TEAL

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(9)
    normal.paragraph_format.space_after = Pt(2)
    normal.paragraph_format.line_spacing = 1.0

    i = 0
    title_done = False
    while i < len(md):
        line = md[i].rstrip()
        stripped = line.strip()

        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(stripped[2:])
            run.bold = True
            run.font.size = Pt(18)
            run.font.color.rgb = NAVY
            title_done = True
            i += 1
            continue

        if stripped.startswith("**") and stripped.endswith("**") and not title_done:
            add_meta_line(doc, stripped.strip("*"))
            i += 1
            continue

        if stripped.startswith("## "):
            add_heading(doc, stripped[3:])
            i += 1
            continue

        if stripped.startswith("|"):
            rows, i = parse_table(md, i)
            add_table(doc, rows)
            continue

        if stripped.startswith("- "):
            add_bullet(doc, stripped[2:])
            i += 1
            continue

        if stripped == "---":
            i += 1
            continue

        if not stripped:
            i += 1
            continue

        # Metadatos de portada y párrafos normales
        if not title_done or (len(stripped) < 120 and ("Preparado para" in stripped or "Corte de cartera" in stripped)):
            add_meta_line(doc, stripped)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(p, stripped, size=8.9)
        i += 1

    doc.save(OUT)
    print(f"Generado: {OUT}")


if __name__ == "__main__":
    build()
