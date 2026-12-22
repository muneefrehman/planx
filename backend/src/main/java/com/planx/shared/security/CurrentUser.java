package com.planx.shared.security;

import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;

import java.util.Optional;
import java.util.UUID;

/** Access to the logged-in user from any module. */
public final class CurrentUser {

    private CurrentUser() {}

    public static Optional<PlanxPrincipal> find() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth != null && auth.getPrincipal() instanceof PlanxPrincipal principal) {
            return Optional.of(principal);
        }
        return Optional.empty();
    }

    public static PlanxPrincipal get() {
        return find().orElseThrow(() -> new IllegalStateException("No logged-in user"));
    }

    /** The organization of the current session. Use this, never an ID from the request. */
    public static UUID organizationId() {
        PlanxPrincipal principal = get();
        if (!principal.hasOrganization()) {
            throw new IllegalStateException("No organization selected");
        }
        return principal.organizationId();
    }

}
