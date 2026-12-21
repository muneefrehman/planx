-- People who can sign in. A user can belong to several organisations (see memberships).
CREATE TABLE users (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    auth_subject    UUID        UNIQUE,          -- Supabase Auth user UUID; NULL while invitation is pending
    email           TEXT        NOT NULL,
    full_name       TEXT        NOT NULL,
    status          TEXT        NOT NULL DEFAULT 'INVITED',
    CONSTRAINT users_status_check CHECK (status IN ('INVITED', 'ACTIVE', 'DISABLED')),
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- One account per e-mail address, regardless of upper/lower case
CREATE UNIQUE INDEX users_email_unique_idx ON users (lower(email));

-- A user's role and details within one organisation.
CREATE TABLE memberships (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id  UUID        NOT NULL REFERENCES organizations (id),
    user_id          UUID        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    role             TEXT        NOT NULL,
    CONSTRAINT memberships_role_check CHECK (role IN ('ADMIN', 'STAFF', 'COACH')),
    job_title        TEXT,
    employee_number  TEXT,
    status           TEXT        NOT NULL DEFAULT 'ACTIVE',
    CONSTRAINT memberships_status_check CHECK (status IN ('ACTIVE', 'DISABLED')),
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT memberships_organization_user_unique UNIQUE (organization_id, user_id)
);

-- "Which organizations does this user belong to?" (used at sign-in)
CREATE INDEX memberships_user_id_idx ON memberships (user_id);

-- Employee numbers are unique within an organisation (when set)
CREATE UNIQUE INDEX memberships_employee_number_unique_idx
    ON memberships (organization_id, employee_number)
    WHERE employee_number IS NOT NULL;

-- Platform-level administrators are separate from company memberships.
CREATE TABLE platform_admins (
    user_id     UUID PRIMARY KEY REFERENCES users (id) ON DELETE CASCADE,
    granted_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
