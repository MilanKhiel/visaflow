from app.worker.risk_engine import evaluate_risk


def test_risk_engine_approved() -> None:
    payment = {
        "amount": 50,
        "card_country": "US",
        "ip_country": "US",
        "card_bin": "123456",
    }
    score, reason, status = evaluate_risk(payment)
    assert score == 0
    assert status == "approved"
    assert reason == "no_rules_triggered"


def test_risk_engine_review() -> None:
    payment = {
        "amount": 1200,
        "card_country": "US",
        "ip_country": "CA",
        "card_bin": "123456",
    }
    score, reason, status = evaluate_risk(payment)
    assert score == 65
    assert status == "review"
    assert "amount>=1000(+35)" in reason
    assert "card_country!=ip_country(+30)" in reason


def test_risk_engine_rejected() -> None:
    payment = {
        "amount": 1500,
        "card_country": "US",
        "ip_country": "GB",
        "card_bin": "777123",
    }
    score, reason, status = evaluate_risk(payment)
    assert score == 110
    assert status == "rejected"
    assert "card_country!=ip_country(+30)" in reason
    assert "card_bin_startswith_777(+45)" in reason
