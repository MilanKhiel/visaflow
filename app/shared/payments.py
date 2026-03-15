from typing import Any, Dict, Optional
from uuid import UUID

from psycopg2.extras import RealDictCursor

from app.shared.db import get_conn


def create_payment_record(payment: Dict[str, Any]) -> None:
    query = """
    INSERT INTO payments (
        id, amount, currency, card_country, ip_country,
        card_bin, merchant_id, status, risk_score, risk_reason
    ) VALUES (
        %(id)s, %(amount)s, %(currency)s, %(card_country)s, %(ip_country)s,
        %(card_bin)s, %(merchant_id)s, %(status)s, %(risk_score)s, %(risk_reason)s
    )
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query, payment)


def get_payment_by_id(payment_id: UUID) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM payments WHERE id = %s"
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (str(payment_id),))
            row = cur.fetchone()
            return dict(row) if row else None


def update_payment_status(payment_id: UUID, status: str) -> None:
    query = "UPDATE payments SET status = %s, updated_at = NOW() WHERE id = %s"
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (status, str(payment_id)))


def update_payment_risk_result(
    payment_id: UUID,
    status: str,
    risk_score: int,
    risk_reason: str,
) -> None:
    query = """
    UPDATE payments
    SET status = %s, risk_score = %s, risk_reason = %s, updated_at = NOW()
    WHERE id = %s
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (status, risk_score, risk_reason, str(payment_id)))
