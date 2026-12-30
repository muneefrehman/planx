package com.planx.auth;

import java.util.UUID;

/** Public API of the auth module: ends logins from other modules. */
public interface UserSessions {

    /** Logs a user out on every device. */
    void endAll(UUID userId);
}
