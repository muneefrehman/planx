package com.planx.auth.service;

import com.planx.auth.config.LinkProperties;
import com.planx.auth.domain.TokenPurpose;
import com.planx.notification.Emails;
import com.planx.user.UserAccounts;
import com.planx.user.UserStatus;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.mail.MailException;
import org.springframework.stereotype.Component;

/**
 * Looks up the user and sends the link in the background. The API answers before this runs, so
 * its response time doesn't reveal whether an account exists.
 */
@Slf4j
@Component
@RequiredArgsConstructor
class PasswordResetMailer {

    private final UserAccounts userAccounts;
    private final OneTimeTokenService tokens;
    private final Emails emails;
    private final LinkProperties properties;

    public void sendLink(String email) {
        userAccounts
            .findCredentialsByEmail(email)
            .filter(user -> user.status() == UserStatus.ACTIVE)
            .flatMap(user -> userAccounts.findById(user.id()))
            .ifPresent(user -> {
                String token = tokens.create(user.id(), TokenPurpose.PASSWORD_RESET);
                try {
                    emails.sendPasswordReset(
                        user.email(), user.fullName(), token, properties.passwordResetValidity()
                    );
                } catch (MailException e) {
                    log.error("Could not send the password reset e-mail for user {}", user.id(), e);
                }
            });
    }

}
