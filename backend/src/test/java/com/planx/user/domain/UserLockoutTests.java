package com.planx.user.domain;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.Duration;
import java.time.Instant;
import org.junit.jupiter.api.Test;

/** The lockout rules in the User entity: 5 wrong passwords lock the account for 15 minutes. */
class UserLockoutTests {

    private static final int MAX_FAILED = 5;
    private static final Duration LOCK = Duration.ofMinutes(15);
    private static final Instant NOW = Instant.parse("2026-12-22T10:00:00Z");

    private final User user = new User("coach@example.com", "Max Muster");

    @Test
    void fourWrongPasswordsDoNotLock() {
        failTimes(4);

        assertThat(user.isLockedAt(NOW)).isFalse();
    }

    @Test
    void fifthWrongPasswordLocksFor15Minutes() {
        failTimes(5);

        assertThat(user.isLockedAt(NOW)).isTrue();
        assertThat(user.isLockedAt(NOW.plus(LOCK).minusSeconds(1))).isTrue();
        assertThat(user.isLockedAt(NOW.plus(LOCK))).isFalse();
    }

    @Test
    void successfulLoginResetsTheCounter() {
        failTimes(4);
        user.registerSuccessfulLogin(NOW);
        failTimes(4);

        assertThat(user.isLockedAt(NOW)).isFalse();
    }

    @Test
    void afterTheLockExpiresTheUserGetsFiveNewAttempts() {
        failTimes(5);
        Instant later = NOW.plus(LOCK);

        for (int i = 0; i < 4; i++) {
            user.registerFailedLogin(MAX_FAILED, LOCK, later);
        }

        assertThat(user.isLockedAt(later)).isFalse();
    }

    private void failTimes(int times) {
        for (int i = 0; i < times; i++) {
            user.registerFailedLogin(MAX_FAILED, LOCK, NOW);
        }
    }
}
