package com.planx.user;

import java.util.UUID;

/** An active membership of a user in an organization. */
public record UserMembership(UUID organizationId, MembershipRole role) {}
