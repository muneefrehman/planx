package com.planx.auth.web;

import java.util.UUID;

/** The logged-in user, as the frontend sees them. */
public record UserResponse(UUID id, String email, String fullName, boolean superAdmin) {
}
