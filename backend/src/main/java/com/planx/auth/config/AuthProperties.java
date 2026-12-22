package com.planx.auth.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

/** Settings under planx.auth in application*.yml. */
@ConfigurationProperties(prefix = "planx.auth")
public record AuthProperties (

    Duration sessionAbsoluteTimeout,
    int maxFailedLogins,
    Duration lockDuration,
    int loginRateLimit,
    Duration loginRateWindow

) {}
