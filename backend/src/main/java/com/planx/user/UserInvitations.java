package com.planx.user;

import com.planx.shared.security.MembershipRole;
import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** Public API of the user module for inviting people to an organization. */
public interface UserInvitations {

    /** @throws InvitationNotPossibleException e.g. if the person is already a member */
    Invitation invite(UUID organizationId, String email, MembershipRole role, Instant expiresAt);

    /** All invitations of an organization that weren't accepted, also expired ones. Newest first. */
    List<Invitation> findByOrganization(UUID organizationId);

    /** Gives an invitation a new expiry date. Empty if this organization has no such invitation. */
    Optional<Invitation> renew(UUID organizationId, UUID invitationId, Instant expiresAt);

    /** Returns false if this organization has no such invitation. */
    boolean withdraw(UUID organizationId, UUID invitationId);

    /** The invitations a person can accept now. */
    List<Invitation> findOpenByUser(UUID userId);

    /** For someone with an account. Empty if they have no such open invitation. */
    Optional<Invitation> accept(UUID userId, UUID invitationId);

    /** For someone new: turns the invited user into a real account and accepts all open invitations. */
    void activateAccount(UUID userId, String fullName, String passwordHash);
}
