package com.planx.auth.web;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Body of POST /api/auth/password-reset/request. */
public record PasswordResetRequest(
    @NotBlank(message = "Bitte geben Sie Ihre E-Mail-Adresse ein.")
    @Email(message = "Bitte geben Sie eine gültige E-Mail-Adresse ein.")
    @Size(max = 254, message = "Die E-Mail-Adresse ist zu lang.")
    String email
) {}
