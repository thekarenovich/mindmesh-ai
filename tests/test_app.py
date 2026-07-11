from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["version"] == "2.0.0"


def test_summary_fallback() -> None:
    text = (
        "Semantic search finds information by meaning instead of exact words. "
        "Embeddings convert text into numerical vectors. "
        "Similar ideas are located close to one another in vector space. "
        "This makes knowledge bases easier to explore and reduces duplicate notes."
    )
    response = client.post("/api/summarize", json={"text": text, "max_points": 3})
    assert response.status_code == 200
    assert response.json()["summary"]


def test_analysis_endpoint() -> None:
    text = (
        "The team needs to validate the onboarding flow with five users. "
        "Semantic search is a key feature of the product. "
        "What retrieval threshold should we use for multilingual notes?"
    )
    response = client.post("/api/analyze", json={"title": "Product research", "text": text})
    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]
    assert isinstance(payload["tags"], list)
    assert 0 <= payload["readability_score"] <= 100


def test_chat_endpoint_has_local_fallback() -> None:
    response = client.post(
        "/api/chat",
        json={
            "question": "What should the team validate?",
            "context": "## Product plan\nThe team needs to validate onboarding with five users.",
            "history": [],
        },
    )
    assert response.status_code == 200
    assert response.json()["answer"]


def test_analysis_endpoint() -> None:
    text = (
        "The team needs to validate the onboarding flow with five users. "
        "Semantic search is a key feature of the product. "
        "What retrieval threshold should we use for multilingual notes?"
    )
    response = client.post("/api/analyze", json={"title": "Product research", "text": text})
    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]
    assert isinstance(payload["tags"], list)
    assert 0 <= payload["readability_score"] <= 100


def test_chat_endpoint_has_local_fallback() -> None:
    response = client.post(
        "/api/chat",
        json={
            "question": "What should the team validate?",
            "context": "## Product plan\nThe team needs to validate onboarding with five users.",
            "history": [],
        },
    )
    assert response.status_code == 200
    assert response.json()["answer"]
