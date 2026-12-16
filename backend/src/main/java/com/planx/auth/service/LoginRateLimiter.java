package com.planx.auth.service;

import com.planx.auth.config.AuthProperties;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import java.awt.*;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Counts login attempts per key (the client IP) in fixed time windows.
 * Kept in memory: fine for one server; with several servers each counts on its own.
 */
@Component
class LoginRateLimiter {

    private static final int CLEANUP_THRESHOLD = 10_000;

    private final int maxAttempts;
    private final Duration window;
    private final Clock clock;
    private final ConcurrentHashMap<String, Window> windows = new ConcurrentHashMap<>();

    @Autowired
    LoginRateLimiter(AuthProperties properties) {
        this(properties.loginRateLimit(), properties.loginRateWindow(), Clock.systemUTC());
    }

    /** For tests: lets them control the time. */
    LoginRateLimiter(int maxAttempts, Duration window, Clock clock) {
        this.maxAttempts = maxAttempts;
        this.window = window;
        this.clock = clock;
    }

    /** Counts one attempt and returns false if the limit for this window is exceeded. */
    boolean tryAcquire(String key) {
        Instant now = clock.instant();
        removeExpiredWindowsIfMapIsLarge(now);

        Window current = windows.compute(key, (k, existing) ->
                existing == null || existing.isExpiredAt(now)
                        ? new Window(now.plus(window), 1)
                        : existing.increment()
            );
        return current.count() <= maxAttempts;
    }

    private void removeExpiredWindowsIfMapIsLarge(Instant now) {
        if (windows.size() > CLEANUP_THRESHOLD) {
            windows.values().removeIf(w -> w.isExpiredAt(now));
        }
    }

    private record Window(Instant resetsAt, int count) {

        boolean isExpiredAt(Instant now) {
            return !now.isBefore(resetsAt);
        }

        Window increment() {
            return new Window(resetsAt, count + 1);
        }
    }

}
