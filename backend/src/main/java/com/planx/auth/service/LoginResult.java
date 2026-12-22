package com.planx.auth.service;

import com.planx.shared.security.PlanxPrincipal;

import java.util.List;

/**
 * The result of a successful login.
 * If the user has exactly one organization, the principal already contains it.
 * With several, principal.hasOrganization() is false and the frontend shows the picker.
 */
public record LoginResult(PlanxPrincipal principal, List<OrganizationOption> organizations) {

    public boolean needsOrganizationSelection() {
        return !principal.hasOrganization() && organizations.size() > 1;
    }

}
