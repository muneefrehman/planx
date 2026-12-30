package com.planx.auth.web;

import com.planx.shared.security.MembershipRole;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/** Body of POST /api/invitations. */
public record InvitationRequest(
    @NotBlank(message = "Bitte geben Sie eine E-Mail-Adresse ein.")
    @Email(message = "Bitte geben Sie eine gültige E-Mail-Adresse ein.")
    @Size(max = 254, message = "Die E-Mail-Adresse ist zu lang.")
    String email,
    @NotNull(message = "Bitte wählen Sie eine Rolle.") MembershipRole role
) {}
