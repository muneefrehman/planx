package com.planx.auth.mapper;

import com.planx.auth.service.OrganizationOption;
import com.planx.auth.web.OrganizationResponse;
import com.planx.auth.web.SessionResponse;
import com.planx.auth.web.UserResponse;
import com.planx.shared.security.PlanxPrincipal;
import com.planx.user.UserAccount;
import org.mapstruct.Mapper;

import java.util.List;

/** Turns service results into the JSON responses of the auth API. */
@Mapper
public interface AuthWebMapper {

    UserResponse toUserResponse(UserAccount account);

    OrganizationResponse toOrganizationResponse(OrganizationOption option);

    List<OrganizationResponse> toOrganizationResponses(List<OrganizationOption> options);

    /** Combines the user, the session's principal and the user's organizations into one answer. */
    default SessionResponse toSessionResponse(
        UserAccount account, PlanxPrincipal principal, List<OrganizationOption> organizations
    ) {
        OrganizationResponse current = organizations.stream()
            .filter(option -> option.id().equals(principal.organizationId()))
            .findFirst()
            .map(this::toOrganizationResponse)
            .orElse(null);

        boolean selectionRequired = !principal.hasOrganization() && organizations.size() > 1;

        return new SessionResponse(
            toUserResponse(account),
            current,
            toOrganizationResponses(organizations),
            selectionRequired
        );
    }

}
