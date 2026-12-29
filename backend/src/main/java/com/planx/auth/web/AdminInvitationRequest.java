package com.planx.auth.web;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Body of POST /api/admin/organizations/{organizationId}/invitations. The role is always ADMIN. */
public record AdminInvitationRequest(
    @NotBlank(message = "Bitte geben Sie eine E-Mail-Adresse ein.")
    @Email(message = "Bitte geben Sie eine gültige E-Mail-Adresse ein.")
    @Size(max = 254, message = "Die E-Mail-Adresse ist zu lang.")
    String email
) {}
