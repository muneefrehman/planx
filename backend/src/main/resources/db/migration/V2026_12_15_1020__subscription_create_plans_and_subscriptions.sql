-- Subscription tiers offered to organizations.
CREATE TABLE plans (
    id                   UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    code                 TEXT        NOT NULL UNIQUE,
    name                 TEXT        NOT NULL,
    description          TEXT,
    monthly_price_cents  INTEGER     CHECK (monthly_price_cents >= 0),  -- NULL = individual price
    max_users            INTEGER     CHECK (max_users > 0),             -- NULL = unlimited
    active               BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Which plan an organization has (current and past).
CREATE TABLE subscriptions (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id  UUID        NOT NULL REFERENCES organizations (id),
    plan_id          UUID        NOT NULL REFERENCES plans (id),
    status           TEXT        NOT NULL DEFAULT 'TRIAL',
    CONSTRAINT subscriptions_status_check
    CHECK (status IN ('TRIAL', 'ACTIVE', 'PAST_DUE', 'CANCELLED', 'EXPIRED')),
    started_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at       TIMESTAMPTZ,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT subscriptions_dates_check CHECK (expires_at IS NULL OR expires_at > started_at)
);

CREATE INDEX subscriptions_organization_id_idx ON subscriptions (organization_id);
CREATE INDEX subscriptions_plan_id_idx ON subscriptions (plan_id);

-- At most one current subscription per organisation; old ones stay as history
CREATE UNIQUE INDEX subscriptions_one_current_per_org_idx
    ON subscriptions (organization_id)
    WHERE status IN ('TRIAL', 'ACTIVE', 'PAST_DUE');
