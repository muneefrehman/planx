package com.planx.notification.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * @param frontendUrl address of the web app, without a slash at the end; links in the e-mails start with it
 */
@ConfigurationProperties(prefix = "planx")
public record EmailProperties(String frontendUrl, Mail mail) {

    /** @param from sender address */
    public record Mail(String from) {}

}
