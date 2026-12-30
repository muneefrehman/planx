package com.planx;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.planx.organization.domain.Organization;
import com.planx.organization.repository.OrganizationRepository;
import com.planx.shared.security.MembershipRole;
import com.planx.user.Invitation;
import com.planx.user.InvitationNotPossibleException;
import com.planx.user.UserAccounts;
import com.planx.user.UserInvitations;
import com.planx.user.UserMembership;
import com.planx.user.UserStatus;
import com.planx.user.domain.User;
import com.planx.user.repository.UserRepository;
import java.time.Duration;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;

/** The rules for invitations in the user module, against a real Postgres. */
@SpringBootTest
@Import(TestcontainersConfiguration.class)
class UserInvitationsTests {

    private static final String EMAIL = "eingeladen@example.com";

    @Autowired UserInvitations invitations;
    @Autowired UserAccounts accounts;
    @Autowired UserRepository users;
    @Autowired OrganizationRepository organizations;

    private UUID nord;
    private UUID sued;

    @BeforeEach
    void createOrganizations() {
        nord = organizations.save(new Organization("Test Nord")).getId();
        sued = organizations.save(new Organization("Test Süd")).getId();
    }

    @AfterEach
    void cleanUp() {
        users.findByEmailIgnoreCase(EMAIL).ifPresent(users::delete); // also deletes the memberships
        organizations.deleteById(nord);
        organizations.deleteById(sued);
    }

    @Test
    void anInvitationGivesNoAccessUntilItIsAccepted() {
        Invitation invitation = invitations.invite(nord, EMAIL, MembershipRole.COACH, inDays(7));
        assertThat(invitation.accountExists()).isFalse();
        assertThat(accounts.findActiveMemberships(invitation.userId())).isEmpty();

        invitations.activateAccount(invitation.userId(), " Erika Muster ", "hash");

        assertThat(accounts.findActiveMemberships(invitation.userId()))
            .containsExactly(new UserMembership(nord, MembershipRole.COACH));
        assertThat(accounts.findById(invitation.userId()).orElseThrow())
            .satisfies(user -> assertThat(user.status()).isEqualTo(UserStatus.ACTIVE))
            .satisfies(user -> assertThat(user.fullName()).isEqualTo("Erika Muster"));
        assertThat(invitations.findByOrganization(nord)).isEmpty();
    }

    @Test
    void someoneWithAnAccountAcceptsOneInvitation() {
        UUID userId = activeUser();
        Invitation toNord = invitations.invite(nord, EMAIL.toUpperCase(), MembershipRole.STAFF, inDays(7));
        invitations.invite(sued, EMAIL, MembershipRole.ADMIN, inDays(7));
        assertThat(toNord.accountExists()).isTrue();
        assertThat(toNord.userId()).isEqualTo(userId);

        assertThat(invitations.accept(userId, toNord.id())).isPresent();

        assertThat(accounts.findActiveMemberships(userId))
            .containsExactly(new UserMembership(nord, MembershipRole.STAFF));
        assertThat(invitations.findOpenByUser(userId)).hasSize(1);
    }

    @Test
    void anExpiredInvitationCannotBeAcceptedUntilItIsRenewed() {
        UUID userId = activeUser();
        Invitation expired = invitations.invite(nord, EMAIL, MembershipRole.STAFF, inDays(-1));

        assertThat(invitations.findOpenByUser(userId)).isEmpty();
        assertThat(invitations.accept(userId, expired.id())).isEmpty();
        assertThat(invitations.findByOrganization(nord)).hasSize(1); // the admin still sees it

        assertThat(invitations.renew(nord, expired.id(), inDays(7))).isPresent();
        assertThat(invitations.accept(userId, expired.id())).isPresent();
    }

    @Test
    void nobodyCanAcceptAnInvitationForSomeoneElse() {
        Invitation invitation = invitations.invite(nord, EMAIL, MembershipRole.ADMIN, inDays(7));

        assertThat(invitations.accept(UUID.randomUUID(), invitation.id())).isEmpty();
    }

    @Test
    void theSamePersonCannotBeInvitedTwice() {
        invitations.invite(nord, EMAIL, MembershipRole.COACH, inDays(7));

        assertThatThrownBy(() -> invitations.invite(nord, EMAIL, MembershipRole.ADMIN, inDays(7)))
            .isInstanceOf(InvitationNotPossibleException.class)
            .hasMessageContaining("ALREADY_INVITED");
    }

    @Test
    void withdrawingTheLastInvitationDeletesThePerson() {
        Invitation toNord = invitations.invite(nord, EMAIL, MembershipRole.COACH, inDays(7));
        Invitation toSued = invitations.invite(sued, EMAIL, MembershipRole.COACH, inDays(7));

        assertThat(invitations.withdraw(nord, toNord.id())).isTrue();
        assertThat(users.findByEmailIgnoreCase(EMAIL)).isPresent(); // still invited to the other one

        assertThat(invitations.withdraw(sued, toSued.id())).isTrue();
        assertThat(users.findByEmailIgnoreCase(EMAIL)).isEmpty();
    }

    @Test
    void withdrawingNeverDeletesARealAccount() {
        activeUser();
        Invitation invitation = invitations.invite(nord, EMAIL, MembershipRole.COACH, inDays(7));

        assertThat(invitations.withdraw(nord, invitation.id())).isTrue();

        assertThat(users.findByEmailIgnoreCase(EMAIL)).isPresent();
    }

    @Test
    void anotherOrganizationCannotTouchTheInvitation() {
        Invitation invitation = invitations.invite(nord, EMAIL, MembershipRole.COACH, inDays(7));

        assertThat(invitations.findByOrganization(sued)).isEmpty();
        assertThat(invitations.renew(sued, invitation.id(), inDays(7))).isEmpty();
        assertThat(invitations.withdraw(sued, invitation.id())).isFalse();
        assertThat(invitations.findByOrganization(nord)).hasSize(1);
    }

    private UUID activeUser() {
        User user = new User(EMAIL, "Erika Muster");
        user.setStatus(UserStatus.ACTIVE);
        return users.save(user).getId();
    }

    private static Instant inDays(int days) {
        return Instant.now().plus(Duration.ofDays(days));
    }
}
