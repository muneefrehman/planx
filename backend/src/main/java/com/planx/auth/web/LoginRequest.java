package com.planx.auth.web;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Body of POST /api/auth/login. */
public record LoginRequest(
    @NotBlank(message = "Bitte geben Sie Ihre E-Mail-Adresse ein.")
    @Email(message = "Bitte geben Sie eine gültige E-Mail-Adresse ein.")
    @Size(max = 254, message = "Die E-Mail-Adresse ist zu lang.")
    String email,

    @NotBlank(message = "Bitte geben Sie Ihr Passwort ein.")
    @Size(max = 200, message = "Das Passwort ist zu lang.")
    String password
) {
    /** Never print the password, e.g. in logs or error messages. */
    @Override
    public String toString() {
        return "LoginRequest[email=" + email + ", password=***]";
    }
}
