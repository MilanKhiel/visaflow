import logging
import time
from uuid import UUID

from app.shared.db import init_db_pool
from app.shared.payments import (
    get_payment_by_id,
    update_payment_risk_result,
    update_payment_status,
)
from app.shared.queue import dequeue_payment, get_redis_client
from app.worker.risk_engine import evaluate_risk

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [worker] %(message)s",
)
logger = logging.getLogger(__name__)


def process_one(payment_id_raw: str) -> None:
    payment_id = UUID(payment_id_raw)
    payment = get_payment_by_id(payment_id)
    if payment is None:
        logger.warning("payment %s not found; skipping", payment_id)
        return

    update_payment_status(payment_id, "processing")
    score, reason, final_status = evaluate_risk(payment)
    update_payment_risk_result(payment_id, final_status, score, reason)
    logger.info(
        "processed payment=%s status=%s score=%s reason=%s",
        payment_id,
        final_status,
        score,
        reason,
    )


def run_worker_forever() -> None:
    init_db_pool()
    get_redis_client()
    logger.info("worker started, waiting for jobs...")
    while True:
        try:
            payment_id = dequeue_payment(timeout_seconds=5)
            if payment_id is None:
                continue
            process_one(payment_id)
        except Exception as exc:
            logger.exception("worker loop failure: %s", exc)
            time.sleep(1)


if __name__ == "__main__":
    run_worker_forever()
