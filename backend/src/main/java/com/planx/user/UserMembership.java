package com.planx.user;

import com.planx.shared.security.MembershipRole;

import java.util.UUID;

/** An active membership of a user in an organization. */
public record UserMembership(UUID organizationId, MembershipRole role) {}
