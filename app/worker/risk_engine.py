from typing import Dict, List, Tuple


def evaluate_risk(payment: Dict) -> Tuple[int, str, str]:
    score = 0
    reasons: List[str] = []

    if float(payment["amount"]) >= 1000:
        score += 35
        reasons.append("amount>=1000(+35)")

    if payment["card_country"] != payment["ip_country"]:
        score += 30
        reasons.append("card_country!=ip_country(+30)")

    if str(payment["card_bin"]).startswith("777"):
        score += 45
        reasons.append("card_bin_startswith_777(+45)")

    if score < 40:
        decision = "approved"
    elif score < 70:
        decision = "review"
    else:
        decision = "rejected"

    reason_text = "; ".join(reasons) if reasons else "no_rules_triggered"
    return score, reason_text, decision
