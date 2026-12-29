package com.planx.auth.web;

import jakarta.validation.constraints.NotBlank;

/** Body of POST /api/auth/password-reset/confirm. The password rules are in PasswordPolicy. */
public record PasswordResetConfirmRequest(
    @NotBlank(message = "Der Link ist unvollständig.") String token,
    @NotBlank(message = "Bitte geben Sie ein neues Passwort ein.") String password) {

    /** Never print the token or the password, e.g. in logs or error messages. */
    @Override
    public String toString() {
        return "PasswordResetConfirmRequest[token=***, password=***]";
    }
}
