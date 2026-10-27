from fastapi.testclient import TestClient

from app import app

def test_user_message_gets_kb_answer_and_is_read_back(tmp_path, monkeypatch):
    monkeypatch.setattr("app.DB_PATH", tmp_path / "chat.db")
    with TestClient(app) as client:
        response = client.post("/api/chat", json={"message": "How do I add an expense?"})
        assert response.status_code == 200
        payload = response.json()
        assert "expense" in payload["answer"].lower()
        assert any("expense" in source["title"].lower() for source in payload["sources"])
        
        history = client.get(
            f"/api/conversations/{payload['conversation_id']}/messages"
        )
        assert history.status_code == 200
        assert [item["content"] for item in history.json()["messages"]] == [
            "How do I add an expense?",
            payload["answer"],
        ]
        
def test_irrelevant_question_is_not_answered_from_product_kb(tmp_path, monkeypatch):
    monkeypatch.setattr("app.DB_PATH", tmp_path / "irrelevant.db")
    with TestClient(app) as client:
        response = client.post(
            "/api/chat", json={"message": "Who won a fictional match on Mars yesterday?"}
        )
        assert response.status_code == 200
        assert response.json()["sources"] == []
        assert "can help" in response.json()["answer"].lower()
