from fastapi.testclient import TestClient

from app import app


def test_income_expense_report_and_history_workflow(tmp_path, monkeypatch):
    monkeypatch.setattr("app.DB_PATH", tmp_path / "workflow.db")
    with TestClient(app) as client:
        income = client.post("/api/chat", json={"message": "add income 50000 salary"})
        expense = client.post(
            "/api/chat", json={"message": "add expense 500 for groceries"}
        )
        assert income.status_code == expense.status_code == 200
        assert "from salary" in income.json()["answer"].lower()
        report = client.get("/api/report")
        assert report.status_code == 200
        assert report.json() == {
            "income": 50000.0,
            "expenses": 500.0,
            "balance": 49500.0,
        }
        history = client.get(
            f"/api/conversations/{expense.json()['conversation_id']}/messages"
        )
        assert len(history.json()["messages"]) == 2


def test_incomplete_finance_request_does_not_create_ledger_entry(tmp_path, monkeypatch):
    monkeypatch.setattr("app.DB_PATH", tmp_path / "validation.db")
    with TestClient(app) as client:
        response = client.post("/api/chat", json={"message": "add expense"})
        assert response.status_code == 200
        assert "provide an amount" in response.json()["answer"].lower()
        assert client.get("/api/report").json() == {
            "income": 0.0,
            "expenses": 0.0,
            "balance": 0.0,
        }
