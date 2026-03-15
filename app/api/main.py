from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException

from app.api.schemas import PaymentCreateRequest, PaymentCreateResponse, PaymentResponse
from app.shared.config import settings
from app.shared.db import close_db_pool, init_db_pool
from app.shared.payments import create_payment_record, get_payment_by_id
from app.shared.queue import enqueue_payment, get_redis_client

app = FastAPI(title=settings.app_name, version="1.0.0")


@app.on_event("startup")
def startup_event() -> None:
    init_db_pool()
    get_redis_client()


@app.on_event("shutdown")
def shutdown_event() -> None:
    close_db_pool()


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/payments", response_model=PaymentCreateResponse, status_code=201)
def create_payment(payload: PaymentCreateRequest) -> PaymentCreateResponse:
    payment_id = uuid4()
    payment_row = {
        "id": str(payment_id),
        "amount": payload.amount,
        "currency": payload.currency,
        "card_country": payload.card_country,
        "ip_country": payload.ip_country,
        "card_bin": payload.card_bin,
        "merchant_id": payload.merchant_id,
        "status": "queued",
        "risk_score": None,
        "risk_reason": None,
    }
    create_payment_record(payment_row)
    enqueue_payment(str(payment_id))
    return PaymentCreateResponse(id=payment_id, status="queued")


@app.get("/payments/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: UUID) -> PaymentResponse:
    row = get_payment_by_id(payment_id)
    if row is None:
        raise HTTPException(status_code=404, detail="payment not found")
    return PaymentResponse(**row)
