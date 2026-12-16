package com.planx.auth.service;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class LoginRateLimiterTests {

    private final TestClock clock = new TestClock(Instant.parse("2026-12-16T10:00:00Z"));
    private final LoginRateLimiter limiter = new LoginRateLimiter(3, Duration.ofMinutes(1), clock);

    @Test
    void allowsAttemptsUpToTheLimitThenBlocks() {
        assertThat(limiter.tryAcquire("1.2.3.4")).isTrue();
        assertThat(limiter.tryAcquire("1.2.3.4")).isTrue();
        assertThat(limiter.tryAcquire("1.2.3.4")).isTrue();
        assertThat(limiter.tryAcquire("1.2.3.4")).isFalse();
    }

    @Test
    void countsEachIpSeparately() {
        limiter.tryAcquire("1.2.3.4");
        limiter.tryAcquire("1.2.3.4");
        limiter.tryAcquire("1.2.3.4");

        assertThat(limiter.tryAcquire("5.6.7.8")).isTrue();
    }

    @Test
    void allowsAgainAfterTheWindow() {
        for (int i = 0; i < 4; i++) {
            limiter.tryAcquire("1.2.3.4");
        }

        clock.advance(Duration.ofMinutes(1));

        assertThat(limiter.tryAcquire("1.2.3.4")).isTrue();
    }

    /** A clock the test can move forward. */
    private static final class TestClock extends Clock {
        private Instant now;

        TestClock(Instant start) {
            this.now = start;
        }

        void advance(Duration duration) {
            now = now.plus(duration);
        }

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }
}
