package com.planx.organization;

import java.time.Instant;
import java.util.UUID;

/** An organization as the PlanX team sees it. */
public record OrganizationDetails(UUID id, String name, boolean active, Instant createdAt) {}
