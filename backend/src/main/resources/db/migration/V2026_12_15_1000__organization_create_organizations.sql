-- Organizations (tenants): the education providers that use PlanX.
CREATE TABLE organizations (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    name        TEXT        NOT NULL,
    legal_name  TEXT,
    email       TEXT,
    phone       TEXT,
    address     TEXT,
    status      TEXT        NOT NULL DEFAULT 'ACTIVE',
    CONSTRAINT organizations_status_check CHECK (status IN ('ACTIVE', 'SUSPENDED', 'ARCHIVED')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
