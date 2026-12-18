from fastapi.testclient import TestClient

from app.main import app
from app.rules.governance import match_guidelines, normalize_domain_terms


def test_normalize_domain_terms() -> None:
    out = normalize_domain_terms("帮我看看大金科能冲吗")
    assert "香港大学金融科技硕士" in out


def test_match_guidelines_selects_relevant_rules() -> None:
    ids = [g.id for g in match_guidelines("帮我润色一下简历")]
    assert "fact_vs_gap" in ids
    assert "no_fabrication" in ids
    assert "evidence_balance" not in ids


def test_health_endpoint() -> None:
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
