"""
Automated Test Suite for Umaima Asif - Task 5 Deliverables
Tests: Live Routing QA Log, Cross-Department Dependency Tracker, Latencies, HTTP Codes
"""

import pytest, json, os

WORKSPACE = os.path.dirname(os.path.abspath(__file__))
XLSX_PATH = os.path.join(WORKSPACE, "Umaima_Asif_HisabDo_Website_Routing_Live_QA_Log.xlsx")
CSV_QA    = os.path.join(WORKSPACE, "Umaima_Asif_HisabDo_Website_Routing_Live_QA_Log.csv")
CSV_DEP   = os.path.join(WORKSPACE, "Umaima_Asif_Cross_Department_Dependency_Owner_Tracker.csv")
DOCX_PATH = os.path.join(WORKSPACE, "Umaima_Asif_HisabDo_Website_Routing_Live_QA_Report.docx")
MD_PATH   = os.path.join(WORKSPACE, "Umaima_Asif_HisabDo_Website_Routing_Live_QA_Report.md")
JSON_PATH = os.path.join(WORKSPACE, "umaima_asif_hisabdo_routing_qa_log.json")

@pytest.fixture(scope="module")
def qa_data():
    with open(JSON_PATH, encoding="utf-8") as f:
        return json.load(f)

def test_deliverable_files_exist():
    for p in [XLSX_PATH, CSV_QA, CSV_DEP, DOCX_PATH, MD_PATH, JSON_PATH]:
        assert os.path.exists(p), f"Missing required deliverable: {p}"
        assert os.path.getsize(p) > 200, f"File unexpectedly small: {p}"

def test_live_qa_cases_count_and_verdicts(qa_data):
    cases = qa_data["live_qa_test_cases"]
    assert len(cases) == 10, f"Expected 10 live QA test cases, got {len(cases)}"
    assert all(c["verdict"] == "PASS" for c in cases), "All test cases must PASS"
    assert all(c["http_status_code"] == 200 for c in cases), "All target URLs must return HTTP 200 OK"

def test_redirection_accuracy_and_latency(qa_data):
    cases = qa_data["live_qa_test_cases"]
    assert all(c["redirection_accuracy"] == "100%" for c in cases)
    assert all(c["latency_ms"] < 500 for c in cases), "All queries must meet sub-500ms latency SLA"

def test_cross_department_dependency_tracker(qa_data):
    deps = qa_data["cross_department_dependencies"]
    assert len(deps) == 10, f"Expected 10 cross-department dependencies, got {len(deps)}"
    assert all(d["target_dept"] == "Department 3 (HisabDo Core Product & Engineering)" or "Department 3" in d["target_dept"] for d in deps)
    assert all(len(d["owner_name"]) > 0 for d in deps), "All dependencies must have an assigned owner"
    assert all("VERIFIED" in d["verification_status"] for d in deps)

def test_qa_summary_metrics(qa_data):
    s = qa_data["qa_summary"]
    assert s["total_queries_tested"] == 10
    assert s["pass_count"] == 10
    assert s["fail_count"] == 0
    assert s["redirection_accuracy"] == "100.0%"
    assert s["total_dependencies_tracked"] == 10
    assert s["unresolved_blockers"] == 0
