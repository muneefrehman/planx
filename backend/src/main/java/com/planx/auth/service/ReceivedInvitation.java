package com.planx.auth.service;

import com.planx.shared.security.MembershipRole;
import java.time.Instant;
import java.util.UUID;

/** An invitation as the invited person sees it. */
public record ReceivedInvitation(UUID id, String organizationName, MembershipRole role, Instant expiresAt) {}
