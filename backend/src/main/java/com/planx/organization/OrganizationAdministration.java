package com.planx.organization;

import java.util.List;
import java.util.UUID;

/**
 * Public API of the organization module for the PlanX team. Everyone else uses {@link Organizations}.
 *
 * <p>Methods with an ID throw {@link OrganizationNotFoundException} if it is unknown.
 */
public interface OrganizationAdministration {

    /** All organizations, also deactivated ones, sorted by name. */
    List<OrganizationDetails> findAll();

    /** @throws OrganizationNameTakenException if the name is already in use */
    OrganizationDetails create(String name);

    /** @throws OrganizationNameTakenException if another organization has this name */
    OrganizationDetails rename(UUID id, String name);

    /** A deactivated organization keeps its data, but nobody can work in it. */
    OrganizationDetails setActive(UUID id, boolean active);

}
