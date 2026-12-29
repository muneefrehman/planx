package com.planx.user;

import java.time.Duration;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** Public API of the user module for login and account data. */
public interface UserAccounts {

    Optional<UserCredentials> findCredentialsByEmail(String email);

    Optional<UserAccount> findById(UUID userId);

    List<UserMembership> findActiveMemberships(UUID userId);

    void recordFailedLogin(UUID userId, int maxFailedLogins, Duration lockDuration);

    void recordSuccessfulLogin(UUID userId);

    /** Stores a new hash, e.g. when the hashing parameters were strengthened. */
    void updatePasswordHash(UUID userId, String newPasswordHash);

    /** The user chose a new password via an e-mail link. Also ends a login lock. */
    void resetPassword(UUID userId, String newPasswordHash);

}
