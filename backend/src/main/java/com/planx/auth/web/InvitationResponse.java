package com.planx.auth.web;

import com.planx.shared.security.MembershipRole;
import com.planx.user.Invitation;
import java.time.Instant;
import java.util.UUID;

/** An invitation as the organization sees it. Doesn't say whether the person already uses PlanX. */
public record InvitationResponse(UUID id, String email, MembershipRole role, Instant expiresAt, boolean expired) {

    static InvitationResponse of(Invitation invitation) {
        return new InvitationResponse(
            invitation.id(),
            invitation.email(),
            invitation.role(),
            invitation.expiresAt(),
            !Instant.now().isBefore(invitation.expiresAt()));
    }
}
