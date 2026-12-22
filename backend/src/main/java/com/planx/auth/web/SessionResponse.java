package com.planx.auth.web;

import java.util.List;

/**
 * Answer of login, select-organization and me: everything the frontend needs after login.
 *
 * @param currentOrganization null until an organization is selected (or for a Super Admin without one)
 * @param organizationSelectionRequired true: show the organization picker before the app
 */
public record SessionResponse(
    UserResponse user,
    OrganizationResponse currentOrganization,
    List<OrganizationResponse> organizations,
    boolean organizationSelectionRequired
) {
}
