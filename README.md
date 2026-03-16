
# Distributed Payment Risk Engine

Production-style backend project that processes payment attempts asynchronously and computes fraud risk.
Distributed Payment Risk Engine is a production-style backend system that accepts payment attempts, queues them asynchronously, evaluates fraud risk, and stores final decisions.

## Architecture

`Client -> FastAPI API -> Redis Queue -> Worker -> PostgreSQL`

- API accepts payment attempts and stores them with status `queued`.
- API pushes payment IDs into a Redis list queue (`RPUSH`).
- Worker consumes IDs with `BLPOP`, evaluates fraud risk, and updates final status.
- PostgreSQL is the source of truth for payment state.
- **API (FastAPI)** validates requests, creates `payment_id`, stores `queued` records, and enqueues IDs.
- **Queue (Redis List)** uses `RPUSH` for enqueue and `BLPOP` for dequeue.
- **Worker** consumes payment IDs, computes risk score, and updates payment status.
- **Database (PostgreSQL)** persists payment lifecycle and risk outcome.

## Project Structure
## Tech Stack

```text
visaflow/
  app/
    api/
      main.py
      schemas.py
    shared/
      config.py
      db.py
      payments.py
      queue.py
    worker/
      main.py
      risk_engine.py
  db/
    init.sql
  tests/
    test_api.py
    test_risk_engine.py
  Dockerfile.api
  Dockerfile.worker
  docker-compose.yml
  requirements.txt
  README.md
- Python
- FastAPI
- Redis
- PostgreSQL
- Docker + Docker Compose
- Kubernetes manifests (`k8s/`)
- pytest

## API Endpoints

- `GET /healthz`
- `POST /payments`
- `GET /payments/{payment_id}`

### Create Payment Request

```json
{
  "amount": "1500.00",
  "currency": "USD",
  "card_country": "US",
  "ip_country": "GB",
  "card_bin": "777123",
  "merchant_id": "merchant-abc"
}
```

### Create Payment Response

```json
{
  "id": "uuid",
  "status": "queued"
}
```

## Run Locally
## Fraud Rules

- `+35` if `amount >= 1000`
- `+30` if `card_country != ip_country`
- `+45` if `card_bin` starts with `777`

Decision logic:

- `score < 40` -> `approved`
- `40 <= score < 70` -> `review`
- `score >= 70` -> `rejected`

Status lifecycle:

`queued -> processing -> approved/review/rejected`

## Run With Docker Compose

```bash
docker compose up --build
```

API is available at `http://localhost:8000`.
API base URL:

## Example cURL Commands
`http://localhost:8000`

Health check:
### Quick cURL Test

```bash
curl http://localhost:8000/healthz
```

Create payment:

```bash
curl -X POST http://localhost:8000/payments \
    "merchant_id": "merchant-abc"
  }'
```

Get payment status:

```bash
curl http://localhost:8000/payments/<payment_id>
```

## Fraud Rules
## Run Tests

- `+35` points if `amount >= 1000`
- `+30` points if `card_country != ip_country`
- `+45` points if `card_bin` starts with `777`
```bash
docker run --rm -v "$PWD":/app -w /app visaflow-api pytest -q
```

Decision:
## Kubernetes Manifests

- `score < 40` -> `approved`
- `40 <= score < 70` -> `review`
- `score >= 70` -> `rejected`
Kubernetes configs are included under `k8s/`:

Worker sets status flow: `queued -> processing -> approved/review/rejected`.
- `namespace.yaml`
- `config.yaml`
- `postgres.yaml`
- `redis.yaml`
- `api.yaml`
- `worker.yaml`

Apply in order:

## Tests
```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/config.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/api.yaml
kubectl apply -f k8s/worker.yaml
```

Run tests locally (with Python dependencies installed):
Port-forward API:

```bash
pytest -q
kubectl -n visaflow port-forward svc/api 8000:8000
```
