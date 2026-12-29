package com.planx.notification;

import java.time.Duration;

/** The e-mails PlanX sends. Other modules use only this interface */
public interface Emails {

    /**
     * Sends the link for choosing a new password
     *
     * @param token the secret part of the link; never log it
     * @throws org.springframework.mail.MailException if the mail server doesn't accept the e-mail
     */
    void sendPasswordReset(String to, String fullName, String token, Duration validity);

    /**
     * Invites someone who has no PlanX account yet. The link lets them choose a name and password.
     *
     * @param token the secret part of the link; never log it
     * @throws org.springframework.mail.MailException if the mail server doesn't accept the e-mail
     */
    void sendInvitation(String to, String organizationName, String token, Duration validity);

    /**
     * Tells someone who already has an account about an invitation. They accept it after logging in.
     *
     * @throws org.springframework.mail.MailException if the mail server doesn't accept the e-mail
     */
    void sendInvitationToExistingUser(String to, String fullName, String organizationName, Duration validity);

}
