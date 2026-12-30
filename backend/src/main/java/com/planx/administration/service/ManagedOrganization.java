package com.planx.administration.service;

import com.planx.organization.OrganizationDetails;
import com.planx.subscription.PlanInfo;
import java.time.Instant;
import java.util.UUID;

/**
 * Everything the PlanX team sees about an organization. Deliberately no names of users and no
 * participant data (GDPR).
 *
 * @param plan null if the organization has no plan yet
 */
public record ManagedOrganization(
    UUID id, String name, boolean active, PlanInfo plan, long userCount, Instant createdAt) {

    static ManagedOrganization of(OrganizationDetails details, PlanInfo plan, long userCount) {
        return new ManagedOrganization(
            details.id(), details.name(), details.active(), plan, userCount, details.createdAt());
    }
}
