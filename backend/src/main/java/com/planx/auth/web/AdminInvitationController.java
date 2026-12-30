package com.planx.auth.web;

import com.planx.auth.service.InvitationService;
import com.planx.auth.service.OrganizationNotAvailableException;
import com.planx.shared.security.MembershipRole;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.UUID;

/** The PlanX team invites the Admins of an organization. It never sees invitations of Staff or Coaches. */
@RestController
@RequestMapping("/api/admin/organizations/{organizationId}/invitations")
@PreAuthorize("hasRole('SUPER_ADMIN')")
@RequiredArgsConstructor
class AdminInvitationController {

    private final InvitationService invitations;

    @GetMapping
    List<InvitationResponse> list(@PathVariable UUID organizationId) {
        return invitations.findAdminInvitations(organizationId).stream()
            .map(InvitationResponse::of)
            .toList();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    InvitationResponse invite(@PathVariable UUID organizationId, @Valid @RequestBody AdminInvitationRequest body) {
        return InvitationResponse.of(invitations.invite(organizationId, body.email(), MembershipRole.ADMIN));
    }

    @PostMapping("/{id}/resend")
    InvitationResponse resend(@PathVariable UUID organizationId, @PathVariable UUID id) {
        return InvitationResponse.of(invitations.resendAdminInvitation(organizationId, id));
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void withdraw(@PathVariable UUID organizationId, @PathVariable UUID id) {
        invitations.withdrawAdminInvitation(organizationId, id);
    }

    @ExceptionHandler(OrganizationNotAvailableException.class)
    ProblemDetail organizationNotAvailable() {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
            HttpStatus.CONFLICT, "Einladungen können nur für aktive Organisationen verschickt werden.");
        problem.setTitle("Organisation nicht aktiv");
        return problem;
    }

}
