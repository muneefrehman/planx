package com.planx.administration.web;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Body for creating or changing an organization. */
public record OrganizationRequest(
    @NotBlank(message = "Bitte geben Sie einen Namen ein.")
    @Size(max = 200, message = "Der Name ist zu lang.")
    String name,
    @NotBlank(message = "Bitte wählen Sie einen Tarif.") String planCode) {}
