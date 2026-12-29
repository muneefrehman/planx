package com.planx.auth.web;

import com.planx.auth.service.InvitationService;
import com.planx.shared.security.CurrentUser;
import com.planx.shared.security.MembershipRole;
import jakarta.validation.Valid;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** For those who invite. Admins always act on the organization of their session. */
@RestController
@RequiredArgsConstructor
class InvitationController {

    private final InvitationService invitations;

    @GetMapping("/api/invitations")
    @PreAuthorize("hasRole('ADMIN')")
    List<InvitationResponse> list() {
        return invitations.findByOrganization(CurrentUser.organizationId()).stream()
            .map(InvitationResponse::of)
            .toList();
    }

    @PostMapping("/api/invitations")
    @PreAuthorize("hasRole('ADMIN')")
    @ResponseStatus(HttpStatus.CREATED)
    InvitationResponse invite(@Valid @RequestBody InvitationRequest body) {
        return InvitationResponse.of(invitations.invite(CurrentUser.organizationId(), body.email(), body.role()));
    }

    @PostMapping("/api/invitations/{id}/resend")
    @PreAuthorize("hasRole('ADMIN')")
    InvitationResponse resend(@PathVariable UUID id) {
        return InvitationResponse.of(invitations.resend(CurrentUser.organizationId(), id));
    }

    @DeleteMapping("/api/invitations/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void withdraw(@PathVariable UUID id) {
        invitations.withdraw(CurrentUser.organizationId(), id);
    }

    /** The PlanX team invites an organization's Admin, usually the first one. */
    @PostMapping("/api/admin/organizations/{organizationId}/invitations")
    @PreAuthorize("hasRole('SUPER_ADMIN')")
    @ResponseStatus(HttpStatus.CREATED)
    InvitationResponse inviteAdmin(
        @PathVariable UUID organizationId, @Valid @RequestBody AdminInvitationRequest body) {
        return InvitationResponse.of(invitations.invite(organizationId, body.email(), MembershipRole.ADMIN));
    }
}
