package com.planx.auth.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

/** How long the links we send by e-mail stay valid */
@ConfigurationProperties(prefix = "planx.auth.links")
public record LinkProperties(Duration passwordResetValidity, Duration invitationValidity) {
}
