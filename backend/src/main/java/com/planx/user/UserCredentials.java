package com.planx.user;

import java.time.Instant;
import java.util.UUID;

/** Everything needed to check a login. Only for the auth module; never return this from an API. */
public record UserCredentials(UUID id, String email, String passwordHash, UserStatus status, boolean superAdmin, Instant lockedUntil) {

    public boolean isLockedAt(Instant now) {
        return lockedUntil != null && lockedUntil.isAfter(now);
    }

}
