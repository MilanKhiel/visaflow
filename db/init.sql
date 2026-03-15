CREATE TABLE IF NOT EXISTS payments (
    id UUID PRIMARY KEY,
    amount NUMERIC NOT NULL,
    currency CHAR(3) NOT NULL,
    card_country CHAR(2) NOT NULL,
    ip_country CHAR(2) NOT NULL,
    card_bin VARCHAR(8) NOT NULL,
    merchant_id VARCHAR(64) NOT NULL,
    status VARCHAR(32) NOT NULL,
    risk_score INTEGER,
    risk_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
