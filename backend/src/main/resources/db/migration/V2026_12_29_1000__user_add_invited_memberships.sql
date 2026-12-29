-- A membership can start as an invitation: INVITED until the person accepts it.
ALTER TABLE memberships
DROP CONSTRAINT memberships_status_check;

ALTER TABLE memberships
    ADD COLUMN invitation_expires_at TIMESTAMPTZ,    -- only set while status is INVITED
    ADD CONSTRAINT memberships_status_check CHECK (status IN ('INVITED', 'ACTIVE', 'DISABLED')),
    ADD CONSTRAINT memberships_invitation_check
        CHECK ((status = 'INVITED') = (invitation_expires_at IS NOT NULL));
