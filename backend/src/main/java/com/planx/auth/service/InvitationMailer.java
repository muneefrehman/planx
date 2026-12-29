package com.planx.auth.service;

import com.planx.auth.config.LinkProperties;
import com.planx.auth.domain.TokenPurpose;
import com.planx.notification.Emails;
import com.planx.user.Invitation;
import com.planx.user.UserAccounts;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.mail.MailException;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Component;

/** Sends invitations in the background, so nobody waits for the mail server. */
@Slf4j
@Component
@RequiredArgsConstructor
class InvitationMailer {

    private final UserAccounts userAccounts;
    private final OneTimeTokenService tokens;
    private final Emails emails;
    private final LinkProperties properties;

    @Async
    public void send(Invitation invitation, String organizationName) {
        try {
            if (invitation.accountExists()) {
                String fullName = userAccounts.findById(invitation.userId()).orElseThrow().fullName();
                emails.sendInvitationToExistingUser(
                    invitation.email(), fullName, organizationName, properties.invitationValidity());
            } else {
                // Cancels an earlier link. The new one also accepts invitations from other organizations.
                String token = tokens.create(invitation.userId(), TokenPurpose.INVITATION);
                emails.sendInvitation(invitation.email(), organizationName, token, properties.invitationValidity());
            }
        } catch (MailException e) {
            log.error("Could not send the e-mail for invitation {}", invitation.id(), e);
        }
    }
}
