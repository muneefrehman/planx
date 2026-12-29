package com.planx.user;

import com.planx.shared.security.MembershipRole;
import java.time.Instant;
import java.util.UUID;

/**
 * An invitation to an organization that hasn't been accepted yet.
 *
 * @param accountExists true if the person already uses PlanX, e.g. in another organization. Never
 *     show this to the person who invites.
 */
public record Invitation(
    UUID id,
    UUID organizationId,
    UUID userId,
    String email,
    MembershipRole role,
    Instant expiresAt,
    boolean accountExists
) {}
