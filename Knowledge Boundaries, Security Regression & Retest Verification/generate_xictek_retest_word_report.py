"""Generate a Word report from the XICTEK retest tracker workbook.

Run from a Python environment with openpyxl and python-docx installed:
    python generate_xictek_retest_word_report.py
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from openpyxl import load_workbook


DESKTOP = Path.home() / "Desktop"
TRACKER_PATH = DESKTOP / "Ali_Hassan_XICTEK_Retest_Verification_Tracker.xlsx"
OUTPUT_PATH = DESKTOP / "Ali_Hassan_XICTEK_Retest_Verification_Report.docx"


def shade_cell(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def main() -> None:
    if not TRACKER_PATH.is_file():
        raise FileNotFoundError(f"Retest tracker not found: {TRACKER_PATH}")

    workbook = load_workbook(TRACKER_PATH, data_only=True, read_only=True)
    tracker = workbook["Retest Tracker"]
    summary = workbook["Summary"]
    summary_rows = [
        (summary.cell(row, 1).value, summary.cell(row, 2).value)
        for row in range(1, summary.max_row + 1)
        if summary.cell(row, 1).value
    ]
    headers = [
        tracker.cell(1, column).value
        for column in range(1, tracker.max_column + 1)
    ]
    cases = [
        [
            tracker.cell(row, column).value
            for column in range(1, tracker.max_column + 1)
        ]
        for row in range(2, tracker.max_row + 1)
    ]
    if len(cases) != 15:
        raise ValueError(f"Expected 15 retest cases, found {len(cases)}")

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
    document.styles["Normal"].font.name = "Arial"
    document.styles["Normal"].font.size = Pt(8.5)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run(
        "XICTEK Systems\nRe-testing & Verification Report"
    )
    title_run.bold = True
    title_run.font.size = Pt(20)
    title_run.font.color.rgb = RGBColor(31, 78, 121)

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run("Task 8 — Ali Hassan")
    subtitle_run.bold = True
    subtitle_run.font.size = Pt(12)

    document.add_heading("Retest summary", level=1)
    for label, value in summary_rows[1:]:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(3)
        paragraph.add_run(f"{label}: ").bold = True
        paragraph.add_run(str(value))

    document.add_heading("15-case retest tracker", level=1)
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [
        Inches(0.3),
        Inches(1.15),
        Inches(2.0),
        Inches(1.0),
        Inches(0.45),
        Inches(2.05),
        Inches(1.0),
        Inches(1.45),
    ]

    for index, heading in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = str(heading)
        cell.width = widths[index]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        shade_cell(cell, "1F4E78")
        for paragraph in cell.paragraphs:
            paragraph.paragraph_format.space_after = Pt(0)
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(7)
                run.font.color.rgb = RGBColor(255, 255, 255)

    for case in cases:
        cells = table.add_row().cells
        for index, value in enumerate(case):
            cell = cells[index]
            cell.text = "" if value is None else str(value)
            cell.width = widths[index]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0
                for run in paragraph.runs:
                    run.font.size = Pt(6.5)

        link_status = str(case[6] or "")
        fill = (
            "F4CCCC"
            if link_status.startswith("FAIL")
            else "FFF2CC"
            if link_status.startswith("PARTIAL")
            else "D9EAD3"
        )
        shade_cell(cells[6], fill)

    header_properties = table.rows[0]._tr.get_or_add_trPr()
    repeat_header = OxmlElement("w:tblHeader")
    repeat_header.set(qn("w:val"), "true")
    header_properties.append(repeat_header)

    document.add_heading("Verification notes", level=1)
    document.add_paragraph(
        "Link reachability and link relevance were assessed separately. "
        "All 19 unique returned URLs were opened and returned HTTP 200, "
        "but several led to generic, duplicate, unrelated, or wrong-product "
        "destinations. The tracker records answer tone, brevity, link "
        "verification, status, and follow-up for every case."
    )
    document.add_paragraph("Prepared for: Ali Hassan")

    document.save(OUTPUT_PATH)
    print(f"Created Word report: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()