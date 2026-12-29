package com.planx.auth.web;

import jakarta.validation.constraints.NotBlank;

/** Body of POST /api/auth/password-reset/check. */
public record PasswordResetCheckRequest(@NotBlank(message = "Der Link ist unvollständig.") String token) {

    /** Never print the token, e.g. in logs or error messages. */
    @Override
    public String toString() {
        return "PasswordResetCheckRequest[token=***]";
    }
}
