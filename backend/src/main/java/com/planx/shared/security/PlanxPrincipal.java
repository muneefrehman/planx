package com.planx.shared.security;

import org.springframework.security.core.AuthenticatedPrincipal;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;

import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * The logged-in user as stored in the session.
 * organizationId and role are null until an organization has been selected.
 */
public record PlanxPrincipal(UUID userId, String email, boolean superAdmin, UUID organizationId, MembershipRole role)
    implements AuthenticatedPrincipal, Serializable {

    /** Used by Spring Session to index sessions by user, so all of a user's sessions can be deleted. */
    @Override
    public String getName() {
        return userId.toString();
    }

    public boolean hasOrganization() {
        return organizationId != null;
    }

    public PlanxPrincipal withOrganization(UUID newOrganizationId, MembershipRole newRole) {
        return new PlanxPrincipal(userId, email, superAdmin, newOrganizationId, newRole);
    }

    /** Roles for Spring Security checks such as hasRole('ADMIN'). */
    public List<GrantedAuthority> authorities() {
        List<GrantedAuthority> authorities = new ArrayList<>();
        if (superAdmin) {
            authorities.add(new SimpleGrantedAuthority("ROLE_SUPER_ADMIN"));
        }
        if (role != null) {
            authorities.add(new SimpleGrantedAuthority("ROLE_" + role.name()));
        }
        return authorities;
    }

}
