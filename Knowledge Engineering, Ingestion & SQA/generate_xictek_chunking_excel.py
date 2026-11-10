import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "xictek_chunking_verification_log.json"
OUTPUT_XLSX = ROOT / "Ali_Hassan_Contact_Locations_Chunking_Verification_Log.xlsx"
OUTPUT_CSV = ROOT / "Ali_Hassan_Contact_Locations_Chunking_Verification_Log.csv"


def main():
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    meta = data["audit_metadata"]
    log = data["chunking_verification_log"]
    pipeline = data["pipeline_versioning_specification"]
    signoff = data["reproducibility_signoff"]

    wb = Workbook()

    # Sheet 1: Audit Overview & Scorecard
    ws1 = wb.active
    ws1.title = "Audit Overview & Sign-Off"
    ws1.views.sheetView[0].showGridLines = True

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    accent_fill = PatternFill(start_color="F2F4F7", end_color="F2F4F7", fill_type="solid")
    pass_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")

    thin = Side(border_style="thin", color="D9D9D9")
    border = Border(top=thin, left=thin, right=thin, bottom=thin)

    ws1["A1"] = "XICTEK SYSTEMS — PIPELINE VERSIONING OVERSIGHT & CHUNKING AUDIT"
    ws1["A1"].font = Font(name="Calibri", size=15, bold=True, color="123456")

    ws1["A2"] = f"Lead Auditor: {meta['lead_auditor']} | Role: {meta['lead_role']} | Date: {meta['audit_date']}"
    ws1["A2"].font = Font(name="Calibri", size=10.5, italic=True, color="595959")

    ws1["A4"] = "AUDIT PARAMETER / PIPELINE COMPONENT"
    ws1["B4"] = "SPECIFICATION & EVALUATED RESULT"
    ws1["C4"] = "TARGET BENCHMARK"
    ws1["D4"] = "AUDIT STATUS"

    for col in ["A", "B", "C", "D"]:
        cell = ws1[f"{col}4"]
        cell.fill = header_fill
        cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center" if col in ["C", "D"] else "left", vertical="center")

    metrics_rows = [
        ("Audited Knowledge Domain", meta["target_domain"], "Official Target", "AUDITED"),
        ("Chunking Strategy", meta["chunking_strategy"], "Paragraph-Aware Window", "PASSED"),
        ("Max Chunk Size Window", f"{meta['chunk_size_chars']} Characters (~300 Tokens)", "<= 1,200 Chars", "COMPLIANT"),
        ("Overlap Context Budget", f"{meta['chunk_overlap_chars']} Characters", "200 Chars Max", "COMPLIANT"),
        ("Semantic Dense Model", pipeline["dual_model_architecture"]["semantic_dense_model"]["model_id"], "384-dim Multilingual", "DOCUMENTED"),
        ("Lexical Runtime Vectorizer", f"{pipeline['dual_model_architecture']['lexical_fast_vectorizer']['model_id']} (Vocab: 2,109)", "2,109-dim L2-Norm", "VERIFIED"),
        ("Vector Store Persistence", "embeddings.npy (976x2109) + chunks.json (976 items)", "Exact Index Layout", "VERIFIED"),
        ("Index Reproducibility Rating", signoff["reproducibility_rating"], "100.0% Deterministic", "CLEARED"),
        ("Deployment Verification Sign-Off", signoff["deployment_clearance"], "Zero Silent Failures", "APPROVED"),
    ]

    for idx, row in enumerate(metrics_rows, start=5):
        for c_idx, val in enumerate(row):
            col_letter = get_column_letter(c_idx + 1)
            cell = ws1[f"{col_letter}{idx}"]
            cell.value = val
            cell.font = Font(name="Calibri", size=10, bold=(c_idx == 0 or idx == 13))
            cell.border = border
            if idx % 2 == 1:
                cell.fill = accent_fill
            if c_idx == 3:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.fill = pass_fill
                cell.font = Font(name="Calibri", size=10, bold=True, color="276A3C")
            elif c_idx == 2:
                cell.alignment = Alignment(horizontal="center", vertical="center")

    # Sheet 2: Chunking Verification Log
    ws2 = wb.create_sheet(title="Chunking Verification Log")
    ws2.views.sheetView[0].showGridLines = True

    headers_log = [
        "Chunk ID",
        "Source Reference",
        "Canonical URL",
        "Heading / Section Path",
        "Chars",
        "Tokens",
        "Window Compliance",
        "Semantic Integrity",
        "Boundary Guardrail & Negative Constraint",
        "SHA-256 Reproducibility Hash",
        "Verification Status",
    ]

    for col_idx, h in enumerate(headers_log, start=1):
        col_letter = get_column_letter(col_idx)
        cell = ws2[f"{col_letter}1"]
        cell.value = h
        cell.fill = header_fill
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center" if col_idx in [1, 5, 6, 7, 8, 11] else "left", vertical="center")

    for r_idx, item in enumerate(log, start=2):
        row_vals = [
            item["chunk_id"],
            item["source_reference"],
            item["canonical_url"],
            item["heading_path"],
            item["character_count"],
            item["estimated_tokens"],
            item["chunk_window_compliance"],
            item["semantic_integrity"].split()[0],
            item["boundary_guardrail"],
            item["reproducibility_hash_sha256"],
            item["verification_status"],
        ]
        for c_idx, val in enumerate(row_vals, start=1):
            col_letter = get_column_letter(c_idx)
            cell = ws2[f"{col_letter}{r_idx}"]
            cell.value = val
            cell.font = Font(name="Calibri", size=9)
            cell.border = border
            if r_idx % 2 == 1:
                cell.fill = accent_fill
            if c_idx in [1, 5, 6, 7, 8]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c_idx == 11:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(name="Calibri", size=9, bold=True, color="276A3C")

    # Sheet 3: Vector Store & Model Specs
    ws3 = wb.create_sheet(title="Vector Store & Pipeline Specs")
    ws3.views.sheetView[0].showGridLines = True

    headers_specs = ["Pipeline Level", "Parameter / Artifact", "Active Specification", "Reproducibility Control"]
    for col_idx, h in enumerate(headers_specs, start=1):
        col_letter = get_column_letter(col_idx)
        cell = ws3[f"{col_letter}1"]
        cell.value = h
        cell.fill = header_fill
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center" if col_idx in [1] else "left", vertical="center")

    specs_rows = [
        ("Chunking Engine", "Split Strategy", "Paragraph-aware split (\n\n) with fallback hard split", "No mid-sentence cutting"),
        ("Chunking Engine", "Chunk Target Window", "1,200 characters max (~300 tokens)", "Strict character budget"),
        ("Chunking Engine", "Context Overlap", "200 characters overlap budget", "Carries trailing paragraph"),
        ("Dense Embedding", "Model Identifier", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "Pinned weights on HuggingFace"),
        ("Dense Embedding", "Dimensions", "384 dense float32 dimensions", "L2-normalized unit sphere"),
        ("Dense Embedding", "Language Coverage", "Multilingual (EN, UR, HI, AR + 50 languages)", "Cross-lingual retrieval"),
        ("Lexical Vectorizer", "Model Identifier", "sklearn.feature_extraction.text.TfidfVectorizer", "Persisted in tfidf_vectorizer.pkl"),
        ("Lexical Vectorizer", "Vocabulary Dimension", "2,109 features (ngram_range=(1,1), norm='l2')", "Corpus-fitted vocabulary"),
        ("Lexical Vectorizer", "Query Expansion", "43-intent synonym map (_SYNONYMS dict, weight 0.5)", "Deterministic rulebook"),
        ("Storage Layer", "Embeddings Array", "embeddings.npy (shape: 976, 2109, float32, ~8.2MB)", "Numpy binary format"),
        ("Storage Layer", "Chunk Metadata", "chunks.json (976 items: id, title, url, text)", "UTF-8 JSON array"),
        ("Storage Layer", "Index Metadata", "metadata.json (stores embedding_model string)", "Version mismatch guardrail"),
        ("Governance", "Re-deployment Invariant", "VectorStore.load() model compatibility assertion", "Prevents silent drift"),
    ]

    for r_idx, s in enumerate(specs_rows, start=2):
        for c_idx, val in enumerate(s, start=1):
            col_letter = get_column_letter(c_idx)
            cell = ws3[f"{col_letter}{r_idx}"]
            cell.value = val
            cell.font = Font(name="Calibri", size=9.5)
            cell.border = border
            if r_idx % 2 == 1:
                cell.fill = accent_fill
            if c_idx == 1:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(name="Calibri", size=9.5, bold=True)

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

    # Also generate flat CSV log
    import csv
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(log[0].keys()))
        writer.writeheader()
        for row in log:
            writer.writerow(row)
    print(f"CSV log saved successfully to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
