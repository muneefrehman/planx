package com.planx.auth.service;

import com.planx.shared.security.MembershipRole;

import java.util.UUID;

/** An organization the user may work in, with their role there. Shown in the organization picker. */
public record OrganizationOption(UUID id, String name, MembershipRole role) {
}
