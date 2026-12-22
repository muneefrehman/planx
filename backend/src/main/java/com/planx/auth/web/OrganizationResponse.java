package com.planx.auth.web;

import com.planx.shared.security.MembershipRole;

import java.util.UUID;

/** An organization the user can work in, with their role there. */
public record OrganizationResponse(UUID id, String name, MembershipRole role) {
}
