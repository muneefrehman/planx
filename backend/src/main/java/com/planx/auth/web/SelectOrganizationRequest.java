package com.planx.auth.web;

import jakarta.validation.constraints.NotNull;

import java.util.UUID;

/** Body of POST /api/auth/select-organization. */
public record SelectOrganizationRequest(
    @NotNull(message = "Bitte wählen Sie eine Organisation.")
    UUID organizationId
) {
}
