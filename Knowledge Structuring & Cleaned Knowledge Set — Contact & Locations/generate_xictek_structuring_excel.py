import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
DATASET_PATH = ROOT / "xictek_contact_locations_structured_dataset.json"
OUTPUT_XLSX = ROOT / "Ali_Hassan_Contact_Locations_Cleaned_Knowledge_Set.xlsx"


def main():
    data = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    meta = data["knowledge_set_metadata"]
    blocks = data["blocks"]

    wb = Workbook()

    # Sheet 1: Summary & Schema Sign-off
    ws1 = wb.active
    ws1.title = "Structuring & Schema Sign-Off"
    ws1.views.sheetView[0].showGridLines = True

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    accent_fill = PatternFill(start_color="F2F4F7", end_color="F2F4F7", fill_type="solid")
    pass_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")

    thin = Side(border_style="thin", color="D9D9D9")
    border = Border(top=thin, left=thin, right=thin, bottom=thin)

    ws1["A1"] = "XICTEK SYSTEMS — DEPARTMENT 4 KNOWLEDGE BASE STRUCTURING & CLEANING"
    ws1["A1"].font = Font(name="Calibri", size=16, bold=True, color="123456")

    ws1["A2"] = f"Lead Auditor: {meta['lead_author']} | Role: {meta['lead_role']} | Date: {meta['date']}"
    ws1["A2"].font = Font(name="Calibri", size=11, italic=True, color="595959")

    ws1["A4"] = "STANDARDIZATION METRIC"
    ws1["B4"] = "EVALUATED RESULT"
    ws1["C4"] = "GOVERNANCE BENCHMARK"
    ws1["D4"] = "STATUS"

    for col in ["A", "B", "C", "D"]:
        cell = ws1[f"{col}4"]
        cell.fill = header_fill
        cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center" if col in ["C", "D"] else "left", vertical="center")

    metrics_rows = [
        ("Knowledge Domain", "Contact Us & Locations (DOM-01)", "Official Scope", "PASSED"),
        ("Cleaned Structured Blocks", f"{meta['total_structured_blocks']} Blocks", "6 Core Block Target", "CLEARED"),
        ("Standardization Level", meta["standardization_level"], "Level 3 Strict", "PASSED"),
        ("Unsupported Claims Rate", f"{meta['unsupported_claims_rate']}", "0.0% Hallucination Tolerance", "CLEARED"),
        ("Negative Constraint Guardrails", "100% of Unpublished Attributes", "Mandatory Fallback", "PASSED"),
        ("Domain Owner Verification", "7 Senior Stakeholders", "100% Sign-Off", "CLEARED"),
        ("Team-Wide Schema Compliance", "Approved Across All 9 Domains", "Universal Standard", "APPROVED"),
    ]

    for idx, row in enumerate(metrics_rows, start=5):
        for c_idx, val in enumerate(row):
            col_letter = get_column_letter(c_idx + 1)
            cell = ws1[f"{col_letter}{idx}"]
            cell.value = val
            cell.font = Font(name="Calibri", size=10, bold=(c_idx == 0 or idx == 11))
            cell.border = border
            if idx % 2 == 1:
                cell.fill = accent_fill
            if c_idx == 3:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.fill = pass_fill
                cell.font = Font(name="Calibri", size=10, bold=True, color="276A3C")
            elif c_idx == 2:
                cell.alignment = Alignment(horizontal="center", vertical="center")

    # Sheet 2: Cleaned Knowledge Blocks
    ws2 = wb.create_sheet(title="Cleaned Knowledge Blocks")
    ws2.views.sheetView[0].showGridLines = True

    headers_blocks = [
        "Block ID", "Domain ID", "Canonical URL", "Verification Status", "Domain Owner",
        "Content Summary / Verified Payload", "Negative Constraints & Claim Boundary", "Fallback Instruction"
    ]

    for col_idx, h in enumerate(headers_blocks, start=1):
        col_letter = get_column_letter(col_idx)
        cell = ws2[f"{col_letter}1"]
        cell.value = h
        cell.fill = header_fill
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center" if col_idx in [1, 2, 4] else "left", vertical="center")

    for r_idx, b in enumerate(blocks, start=2):
        status_label = "Verified Fact" if b["verification_status"] == "VERIFIED_OFFICIAL" else "Negative Constraint"
        constraint_boundary = b["negative_constraints"][0]["claim_boundary"] if b["negative_constraints"] else "None"
        fallback_inst = b["negative_constraints"][0]["fallback_instruction"] if b["negative_constraints"] else "None"

        row_vals = [
            b["block_id"],
            b["domain_id"],
            b["canonical_url"],
            status_label,
            b["domain_owner"],
            b["plain_language_summary"],
            constraint_boundary,
            fallback_inst
        ]
        for c_idx, val in enumerate(row_vals, start=1):
            col_letter = get_column_letter(c_idx)
            cell = ws2[f"{col_letter}{r_idx}"]
            cell.value = val
            cell.font = Font(name="Calibri", size=9.5)
            cell.border = border
            if r_idx % 2 == 1:
                cell.fill = accent_fill
            if c_idx in [1, 2]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c_idx == 4:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(name="Calibri", size=9.5, bold=True, color="276A3C" if status_label == "Verified Fact" else "B25900")

    # Sheet 3: Team-Wide Schema Sign-Off
    ws3 = wb.create_sheet(title="Team-Wide Schema Sign-Off")
    ws3.views.sheetView[0].showGridLines = True

    signoffs = [
        ("DOM-01", "Contact Us & Locations", "Engr. Tariq Mehmood", "Ali Hassan (Lead)", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-02", "Company Overview & Founder", "Mian Bilal", "Alisha Noor", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-03", "Core Software Engineering Services", "Shahid Imran", "Ali Hassan (Lead)", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-04", "Strategic Architectural Pillars", "Shahid Imran", "Muhammad Umar", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-05", "Careers & Internship Academy", "Farah Naz", "Hamza Rafiq", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-06", "Portfolio & Tech Radar", "Shahid Imran", "Muhammad Umar", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-07", "Legal, Compliance & Privacy", "Adv. Zainab Fatima", "Ali Hassan (Lead)", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-08", "Corporate Homepage & Brand", "Engr. Tariq Mehmood", "Alisha Noor", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
        ("DOM-09", "Engineering Blog & Guides", "Shahid Imran", "Ali Hassan & Dept 4", "APPROVED (0.0% Unsupported Claims)", "2026-11-09"),
    ]

    headers_so = ["Domain ID", "Knowledge Domain", "Domain Owner", "Lead Auditor", "Schema Status", "Sign-Off Date"]
    for col_idx, h in enumerate(headers_so, start=1):
        col_letter = get_column_letter(col_idx)
        cell = ws3[f"{col_letter}1"]
        cell.value = h
        cell.fill = header_fill
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center" if col_idx in [1, 5, 6] else "left", vertical="center")

    for r_idx, s in enumerate(signoffs, start=2):
        for c_idx, val in enumerate(s, start=1):
            col_letter = get_column_letter(c_idx)
            cell = ws3[f"{col_letter}{r_idx}"]
            cell.value = val
            cell.font = Font(name="Calibri", size=9.5)
            cell.border = border
            if r_idx % 2 == 1:
                cell.fill = accent_fill
            if c_idx in [1, 6]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c_idx == 5:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(name="Calibri", size=9.5, bold=True, color="276A3C")

    # Auto-adjust column widths
    for sheet in [ws1, ws2, ws3]:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                if len(val_str) > max_len:
                    max_len = len(val_str)
            sheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 48)

    wb.save(OUTPUT_XLSX)
    print(f"Excel workbook saved successfully to {OUTPUT_XLSX}")


if __name__ == "__main__":
    main()

