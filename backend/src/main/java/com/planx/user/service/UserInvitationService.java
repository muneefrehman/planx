package com.planx.user.service;

import com.planx.shared.security.MembershipRole;
import com.planx.user.Invitation;
import com.planx.user.InvitationNotPossibleException;
import com.planx.user.InvitationNotPossibleException.Reason;
import com.planx.user.UserInvitations;
import com.planx.user.UserStatus;
import com.planx.user.domain.Membership;
import com.planx.user.domain.MembershipStatus;
import com.planx.user.domain.User;
import com.planx.user.mapper.UserAccountMapper;
import com.planx.user.repository.MembershipRepository;
import com.planx.user.repository.UserRepository;
import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
class UserInvitationService implements UserInvitations {

    private final UserRepository users;
    private final MembershipRepository memberships;
    private final UserAccountMapper mapper;

    @Override
    @Transactional
    public Invitation invite(UUID organizationId, String email, MembershipRole role, Instant expiresAt) {
        // A new person has no name yet, so the e-mail address stands in until they accept
        User user = users.findByEmailIgnoreCase(email.trim()).orElseGet(() -> users.save(new User(email, email.trim())));
        if (user.getStatus() == UserStatus.DISABLED) {
            throw new InvitationNotPossibleException(Reason.ACCOUNT_DISABLED);
        }

        memberships.findByOrganizationIdAndUserId(organizationId, user.getId()).ifPresent(existing -> {
            throw new InvitationNotPossibleException(
                switch (existing.getStatus()) {
                    case INVITED -> Reason.ALREADY_INVITED;
                    case ACTIVE -> Reason.ALREADY_MEMBER;
                    case DISABLED -> Reason.MEMBERSHIP_DISABLED;
                });
        });

        return mapper.toInvitation(memberships.save(Membership.invited(organizationId, user, role, expiresAt)));
    }

    @Override
    public List<Invitation> findByOrganization(UUID organizationId) {
        return memberships
            .findByOrganizationIdAndStatusOrderByCreatedAtDesc(organizationId, MembershipStatus.INVITED)
            .stream()
            .map(mapper::toInvitation)
            .toList();
    }

    @Override
    @Transactional
    public Optional<Invitation> renew(UUID organizationId, UUID invitationId, Instant expiresAt) {
        Optional<Membership> invitation = memberships.findByIdAndOrganizationIdAndStatus(
            invitationId, organizationId, MembershipStatus.INVITED);
        invitation.ifPresent(membership -> membership.setInvitationExpiresAt(expiresAt));
        return invitation.map(mapper::toInvitation);
    }

    @Override
    @Transactional
    public boolean withdraw(UUID organizationId, UUID invitationId) {
        Optional<UUID> userId = memberships
            .findByIdAndOrganizationIdAndStatus(invitationId, organizationId, MembershipStatus.INVITED)
            .map(membership -> membership.getUser().getId());
        if (userId.isEmpty() || memberships.deleteInvitation(invitationId, organizationId) == 0) {
            return false;
        }
        users.deleteIfOnlyInvited(userId.get()); // don't keep data of people who never joined
        return true;
    }

    @Override
    public List<Invitation> findOpenByUser(UUID userId) {
        return openInvitations(userId).stream().map(mapper::toInvitation).toList();
    }

    @Override
    @Transactional
    public Optional<Invitation> accept(UUID userId, UUID invitationId) {
        Optional<Membership> open = openInvitations(userId).stream()
            .filter(membership -> membership.getId().equals(invitationId))
            .findFirst();
        Optional<Invitation> accepted = open.map(mapper::toInvitation);
        open.ifPresent(Membership::acceptInvitation);
        return accepted;
    }

    @Override
    @Transactional
    public void activateAccount(UUID userId, String fullName, String passwordHash) {
        User user = users.findById(userId).orElseThrow();
        if (user.getStatus() != UserStatus.INVITED) {
            throw new IllegalStateException("Only invited users can be activated: " + userId);
        }
        user.activate(fullName.trim(), passwordHash);
        openInvitations(userId).forEach(Membership::acceptInvitation);
    }

    private List<Membership> openInvitations(UUID userId) {
        Instant now = Instant.now();
        return memberships.findByUserIdAndStatus(userId, MembershipStatus.INVITED).stream()
            .filter(membership -> membership.isOpenInvitationAt(now))
            .toList();
    }
}
