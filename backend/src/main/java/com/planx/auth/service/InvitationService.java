package com.planx.auth.service;

import com.planx.auth.config.LinkProperties;
import com.planx.auth.domain.TokenPurpose;
import com.planx.organization.OrganizationSummary;
import com.planx.organization.Organizations;
import com.planx.shared.security.MembershipRole;
import com.planx.user.Invitation;
import com.planx.user.UserAccount;
import com.planx.user.UserAccounts;
import com.planx.user.UserInvitations;
import com.planx.user.UserStatus;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Inviting people to an organization, and accepting an invitation. */
@Service
public class InvitationService {

    private final LoginRateLimiter emailsPerOrganization =
        new LoginRateLimiter(50, Duration.ofHours(1), Clock.systemUTC());

    private final UserInvitations invitations;
    private final UserAccounts userAccounts;
    private final Organizations organizations;
    private final InvitationMailer mailer;
    private final OneTimeTokenService tokens;
    private final PasswordPolicy passwordPolicy;
    private final PasswordEncoder passwordEncoder;
    private final LinkProperties properties;

    InvitationService(
        UserInvitations invitations,
        UserAccounts userAccounts,
        Organizations organizations,
        InvitationMailer mailer,
        OneTimeTokenService tokens,
        PasswordPolicy passwordPolicy,
        PasswordEncoder passwordEncoder,
        LinkProperties properties) {
        this.invitations = invitations;
        this.userAccounts = userAccounts;
        this.organizations = organizations;
        this.mailer = mailer;
        this.tokens = tokens;
        this.passwordPolicy = passwordPolicy;
        this.passwordEncoder = passwordEncoder;
        this.properties = properties;
    }

    // --- For the organization ---

    // Not @Transactional: the invitation must be saved before the mailer starts in the background
    public Invitation invite(UUID organizationId, String email, MembershipRole role) {
        String organizationName = activeOrganizationName(organizationId);
        checkLimit(organizationId);
        Invitation invitation = save(organizationId, email, role);
        mailer.send(invitation, organizationName);
        return invitation;
    }

    private Invitation save(UUID organizationId, String email, MembershipRole role) {
        try {
            return invitations.invite(organizationId, email, role, newExpiry());
        } catch (DataIntegrityViolationException e) {
            // Someone invited the same address at the same moment. Now that is saved, so the rules apply.
            return invitations.invite(organizationId, email, role, newExpiry());
        }
    }

    public List<Invitation> findByOrganization(UUID organizationId) {
        return invitations.findByOrganization(organizationId);
    }

    /** Sends the e-mail again and starts a new validity period. */
    public Invitation resend(UUID organizationId, UUID invitationId) {
        String organizationName = activeOrganizationName(organizationId);
        checkLimit(organizationId);
        Invitation invitation = invitations
            .renew(organizationId, invitationId, newExpiry())
            .orElseThrow(InvitationNotFoundException::new);
        mailer.send(invitation, organizationName);
        return invitation;
    }

    public void withdraw(UUID organizationId, UUID invitationId) {
        if (!invitations.withdraw(organizationId, invitationId)) {
            throw new InvitationNotFoundException();
        }
    }

    // --- For the PlanX team: only invitations of Admins ---

    public List<Invitation> findAdminInvitations(UUID organizationId) {
        return invitations.findByOrganization(organizationId).stream()
            .filter(invitation -> invitation.role() == MembershipRole.ADMIN)
            .toList();
    }

    public Invitation resendAdminInvitation(UUID organizationId, UUID invitationId) {
        checkIsAdminInvitation(organizationId, invitationId);
        return resend(organizationId, invitationId);
    }

    public void withdrawAdminInvitation(UUID organizationId, UUID invitationId) {
        checkIsAdminInvitation(organizationId, invitationId);
        withdraw(organizationId, invitationId);
    }

    private void checkIsAdminInvitation(UUID organizationId, UUID invitationId) {
        if (findAdminInvitations(organizationId).stream().noneMatch(i -> i.id().equals(invitationId))) {
            throw new InvitationNotFoundException();
        }
    }

    // --- For someone new, with the link from the e-mail ---

    public InvitationLink checkLink(String token) {
        UserAccount user = tokens.findUser(token, TokenPurpose.INVITATION)
            .flatMap(userAccounts::findById)
            .filter(found -> found.status() == UserStatus.INVITED)
            .orElseThrow(InvalidLinkException::new);
        List<String> names =
            findReceived(user.id()).stream().map(ReceivedInvitation::organizationName).toList();
        if (names.isEmpty()) {
            throw new InvalidLinkException();
        }
        return new InvitationLink(user.email(), names);
    }

    /** All or nothing: if anything fails, the link stays valid. */
    @Transactional
    public void acceptWithLink(String token, String fullName, String password) {
        passwordPolicy.check(password);

        UUID userId = tokens.use(token, TokenPurpose.INVITATION)
            .flatMap(userAccounts::findById)
            .filter(user -> user.status() == UserStatus.INVITED)
            .filter(user -> !findReceived(user.id()).isEmpty()) // may have been withdrawn
            .orElseThrow(InvalidLinkException::new)
            .id();

        invitations.activateAccount(userId, fullName, passwordEncoder.encode(password));
    }

    // --- For someone who is logged in ---

    /** Open invitations of active organizations. */
    public List<ReceivedInvitation> findReceived(UUID userId) {
        List<Invitation> open = invitations.findOpenByUser(userId);
        if (open.isEmpty()) {
            return List.of();
        }
        Map<UUID, String> names = organizations
            .findActiveByIds(open.stream().map(Invitation::organizationId).toList())
            .stream()
            .collect(Collectors.toMap(OrganizationSummary::id, OrganizationSummary::name));
        return open.stream()
            .filter(invitation -> names.containsKey(invitation.organizationId()))
            .map(invitation -> new ReceivedInvitation(
                invitation.id(),
                names.get(invitation.organizationId()),
                invitation.role(),
                invitation.expiresAt()))
            .toList();
    }

    public void accept(UUID userId, UUID invitationId) {
        invitations.accept(userId, invitationId).orElseThrow(InvitationNotFoundException::new);
    }

    private String activeOrganizationName(UUID organizationId) {
        return organizations.findActiveByIds(List.of(organizationId)).stream()
            .findFirst()
            .map(OrganizationSummary::name)
            .orElseThrow(OrganizationNotAvailableException::new);
    }

    private void checkLimit(UUID organizationId) {
        if (!emailsPerOrganization.tryAcquire(organizationId.toString())) {
            throw new TooManyInvitationsException();
        }
    }

    private Instant newExpiry() {
        return Instant.now().plus(properties.invitationValidity());
    }
}
