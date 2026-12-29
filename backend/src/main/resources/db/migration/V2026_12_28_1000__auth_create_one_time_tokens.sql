-- One-time links sent by e-mail: password reset and invitation.
CREATE TABLE one_time_tokens (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID        NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    purpose     TEXT        NOT NULL
        CONSTRAINT one_time_tokens_purpose_check CHECK (purpose IN ('PASSWORD_RESET', 'INVITATION')),
    -- SHA-256 of the token as 64 hex characters. The token itself is only in the e-mail.
    token_hash  TEXT        NOT NULL
        CONSTRAINT one_time_tokens_token_hash_unique UNIQUE
        CONSTRAINT one_time_tokens_token_hash_check CHECK (char_length(token_hash) = 64),
    expires_at  TIMESTAMPTZ NOT NULL,
    used_at     TIMESTAMPTZ,                    -- NULL until the link has been used
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- "Which links does this user have?" (used to cancel old links)
CREATE INDEX one_time_tokens_user_id_idx ON one_time_tokens (user_id);
