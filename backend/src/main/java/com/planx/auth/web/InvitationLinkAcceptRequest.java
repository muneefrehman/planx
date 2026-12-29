package com.planx.auth.web;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Body of POST /api/auth/invitation-link/accept. The password rules are in PasswordPolicy. */
public record InvitationLinkAcceptRequest(
    @NotBlank(message = "Der Link ist unvollständig.") String token,
    @NotBlank(message = "Bitte geben Sie Ihren Namen ein.")
    @Size(max = 200, message = "Der Name ist zu lang.")
    String fullName,
    @NotBlank(message = "Bitte geben Sie ein Passwort ein.") String password) {

    /** Never print the token or the password, e.g. in logs or error messages. */
    @Override
    public String toString() {
        return "InvitationLinkAcceptRequest[token=***, password=***]";
    }
}
