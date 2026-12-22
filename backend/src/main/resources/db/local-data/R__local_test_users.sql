-- LOCAL TEST DATA ONLY. Loaded only with the "local" profile (see application-local.yml).
-- Made-up people and organizations; never put real data here.
--
-- All test users have the password:  PlanX-Lokal-2026!
-- The hash below is Argon2id with the settings from PasswordConfig.
--
-- This is a repeatable migration: Flyway runs it again whenever this file changes.
-- Running it again also resets the test users (active, unlocked, password as above).

INSERT INTO organizations (id, name, status)
VALUES ('00000000-0000-0000-0000-00000000a001', 'Bildungsträger Nord (Test)', 'ACTIVE'),
       ('00000000-0000-0000-0000-00000000a002', 'Bildungsträger Süd (Test)', 'ACTIVE')
    ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, status = EXCLUDED.status;

INSERT INTO users (id, email, full_name, password_hash, is_super_admin, status)
VALUES
    -- Admin in one organization: logs straight in
    ('00000000-0000-0000-0000-00000000b001', 'admin@planx.test', 'Anna Admin',
     '{argon2}$argon2id$v=19$m=19456,t=2,p=1$pf7sN9GXedyvEJ8E8P8nxw$MdpEoI58l13HgojqGSGCLVsRUu/Ip0ihgibkj+ddKJQ', FALSE, 'ACTIVE'),
    -- Coach in Nord and Staff in Süd: sees the organization picker
    ('00000000-0000-0000-0000-00000000b002', 'coach@planx.test', 'Clara Coach',
     '{argon2}$argon2id$v=19$m=19456,t=2,p=1$pf7sN9GXedyvEJ8E8P8nxw$MdpEoI58l13HgojqGSGCLVsRUu/Ip0ihgibkj+ddKJQ', FALSE, 'ACTIVE'),
    -- PlanX team: no organization needed
    ('00000000-0000-0000-0000-00000000b003', 'superadmin@planx.test', 'Sam Superadmin',
     '{argon2}$argon2id$v=19$m=19456,t=2,p=1$pf7sN9GXedyvEJ8E8P8nxw$MdpEoI58l13HgojqGSGCLVsRUu/Ip0ihgibkj+ddKJQ', TRUE, 'ACTIVE')
    ON CONFLICT (id) DO UPDATE SET
    email = EXCLUDED.email,
                            full_name = EXCLUDED.full_name,
                            password_hash = EXCLUDED.password_hash,
                            is_super_admin = EXCLUDED.is_super_admin,
                            status = EXCLUDED.status,
                            failed_login_attempts = 0,
                            locked_until = NULL;

INSERT INTO memberships (organization_id, user_id, role, status)
VALUES ('00000000-0000-0000-0000-00000000a001', '00000000-0000-0000-0000-00000000b001', 'ADMIN', 'ACTIVE'),
       ('00000000-0000-0000-0000-00000000a001', '00000000-0000-0000-0000-00000000b002', 'COACH', 'ACTIVE'),
       ('00000000-0000-0000-0000-00000000a002', '00000000-0000-0000-0000-00000000b002', 'STAFF', 'ACTIVE')
    ON CONFLICT (organization_id, user_id) DO UPDATE SET role = EXCLUDED.role, status = EXCLUDED.status;
