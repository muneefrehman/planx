-- Brute-force protection: lock an account for a while after too many failed logins.
ALTER TABLE users
    ADD COLUMN failed_login_attempts INT NOT NULL DEFAULT 0,
    ADD COLUMN locked_until          TIMESTAMP WITH TIME ZONE;

ALTER TABLE users
    ADD CONSTRAINT users_failed_login_attempts_check CHECK (failed_login_attempts >= 0);
