package com.planx.auth.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.planx.auth.config.AuthProperties;
import com.planx.auth.service.LoginFailedException.Reason;
import com.planx.organization.OrganizationSummary;
import com.planx.organization.Organizations;
import com.planx.shared.security.MembershipRole;
import com.planx.shared.security.PlanxPrincipal;
import com.planx.user.UserAccounts;
import com.planx.user.UserCredentials;
import com.planx.user.UserMembership;
import com.planx.user.UserStatus;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.argon2.Argon2PasswordEncoder;
import org.springframework.security.crypto.password.DelegatingPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

/** The login rules, without Spring or a database. */
class AuthServiceTests {

    private static final String PASSWORD = "Richtiges-Passwort-1";
    private static final String IP = "203.0.113.7";
    private static final UUID NORD = UUID.randomUUID();
    private static final UUID SUED = UUID.randomUUID();

    /** Same format as PasswordConfig, but with light settings so the tests stay fast. */
    private final PasswordEncoder encoder =
        new DelegatingPasswordEncoder("argon2", Map.of("argon2", new Argon2PasswordEncoder(16, 32, 1, 1024, 1)));
    private final String hash = encoder.encode(PASSWORD);

    private final UserAccounts userAccounts = mock(UserAccounts.class);
    private final Organizations organizations = mock(Organizations.class);
    private final AuthProperties properties =
        new AuthProperties(Duration.ofHours(12), 5, Duration.ofMinutes(15), 10, Duration.ofMinutes(1));

    private final AuthService service = newService(new LoginRateLimiter(10, Duration.ofMinutes(1), Clock.systemUTC()));

    @Test
    void unknownEmailIsRejectedWithoutCountingAnything() {
        when(userAccounts.findCredentialsByEmail("niemand@example.com")).thenReturn(Optional.empty());

        assertLoginFails("niemand@example.com", PASSWORD, Reason.INVALID_CREDENTIALS);
        verify(userAccounts, never()).recordFailedLogin(any(), anyInt(), any());
    }

    @Test
    void wrongPasswordCountsAFailedAttempt() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, false, null);

        assertLoginFails(user.email(), "falsch", Reason.INVALID_CREDENTIALS);
        verify(userAccounts).recordFailedLogin(user.id(), 5, Duration.ofMinutes(15));
    }

    @Test
    void lockedAccountIsRejectedEvenWithTheRightPassword() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, false, Instant.now().plusSeconds(600));

        assertLoginFails(user.email(), PASSWORD, Reason.ACCOUNT_LOCKED);
        verify(userAccounts, never()).recordSuccessfulLogin(any());
        verify(userAccounts, never()).recordFailedLogin(any(), anyInt(), any());
    }

    @Test
    void disabledAccountLooksLikeAWrongPassword() {
        UserCredentials user = givenUser(UserStatus.DISABLED, false, null);

        assertLoginFails(user.email(), PASSWORD, Reason.INVALID_CREDENTIALS);
        verify(userAccounts, never()).recordSuccessfulLogin(any());
    }

    @Test
    void oneOrganizationIsSelectedAutomatically() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, false, null);
        givenMemberships(user, new UserMembership(NORD, MembershipRole.COACH));
        givenActiveOrganizations(new OrganizationSummary(NORD, "Nord"));

        LoginResult result = service.login(user.email(), PASSWORD, IP);

        assertThat(result.principal().organizationId()).isEqualTo(NORD);
        assertThat(result.principal().role()).isEqualTo(MembershipRole.COACH);
        assertThat(result.needsOrganizationSelection()).isFalse();
        verify(userAccounts).recordSuccessfulLogin(user.id());
    }

    @Test
    void severalOrganizationsNeedASelectionSortedByName() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, false, null);
        givenMemberships(
            user, new UserMembership(SUED, MembershipRole.STAFF), new UserMembership(NORD, MembershipRole.COACH));
        givenActiveOrganizations(new OrganizationSummary(SUED, "Süd"), new OrganizationSummary(NORD, "Nord"));

        LoginResult result = service.login(user.email(), PASSWORD, IP);

        assertThat(result.principal().hasOrganization()).isFalse();
        assertThat(result.needsOrganizationSelection()).isTrue();
        assertThat(result.organizations()).extracting(OrganizationOption::name).containsExactly("Nord", "Süd");
    }

    @Test
    void inactiveOrganizationsAreLeftOut() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, false, null);
        givenMemberships(
            user, new UserMembership(NORD, MembershipRole.COACH), new UserMembership(SUED, MembershipRole.STAFF));
        givenActiveOrganizations(new OrganizationSummary(NORD, "Nord")); // Süd is suspended

        LoginResult result = service.login(user.email(), PASSWORD, IP);

        assertThat(result.principal().organizationId()).isEqualTo(NORD);
        assertThat(result.organizations()).hasSize(1);
    }

    @Test
    void userWithoutOrganizationIsRejected() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, false, null);
        givenMemberships(user);

        assertLoginFails(user.email(), PASSWORD, Reason.NO_ACTIVE_ORGANIZATION);
    }

    @Test
    void superAdminNeedsNoOrganization() {
        UserCredentials user = givenUser(UserStatus.ACTIVE, true, null);
        givenMemberships(user);

        LoginResult result = service.login(user.email(), PASSWORD, IP);

        assertThat(result.principal().superAdmin()).isTrue();
        assertThat(result.principal().hasOrganization()).isFalse();
        assertThat(result.needsOrganizationSelection()).isFalse();
    }

    @Test
    void tooManyAttemptsFromOneIpAreBlocked() {
        AuthService strict = newService(new LoginRateLimiter(2, Duration.ofMinutes(1), Clock.systemUTC()));
        when(userAccounts.findCredentialsByEmail(any())).thenReturn(Optional.empty());

        assertThatThrownBy(() -> strict.login("a@example.com", "x", IP)).isInstanceOf(LoginFailedException.class);
        assertThatThrownBy(() -> strict.login("b@example.com", "x", IP)).isInstanceOf(LoginFailedException.class);
        assertThatThrownBy(() -> strict.login("c@example.com", "x", IP))
            .isInstanceOf(TooManyLoginAttemptsException.class);
    }

    @Test
    void selectingAnOwnOrganizationSetsItsRole() {
        UUID userId = UUID.randomUUID();
        when(userAccounts.findActiveMemberships(userId))
            .thenReturn(List.of(new UserMembership(NORD, MembershipRole.COACH), new UserMembership(SUED, MembershipRole.STAFF)));
        givenActiveOrganizations(new OrganizationSummary(NORD, "Nord"), new OrganizationSummary(SUED, "Süd"));
        PlanxPrincipal withoutOrganization = new PlanxPrincipal(userId, "coach@example.com", false, null, null);

        PlanxPrincipal selected = service.selectOrganization(withoutOrganization, SUED);

        assertThat(selected.organizationId()).isEqualTo(SUED);
        assertThat(selected.role()).isEqualTo(MembershipRole.STAFF);
    }

    @Test
    void selectingAForeignOrganizationIsRefused() {
        UUID userId = UUID.randomUUID();
        when(userAccounts.findActiveMemberships(userId)).thenReturn(List.of(new UserMembership(NORD, MembershipRole.COACH)));
        givenActiveOrganizations(new OrganizationSummary(NORD, "Nord"));
        PlanxPrincipal principal = new PlanxPrincipal(userId, "coach@example.com", false, NORD, MembershipRole.COACH);

        assertThatThrownBy(() -> service.selectOrganization(principal, UUID.randomUUID()))
            .isInstanceOf(OrganizationNotAvailableException.class);
    }

    private AuthService newService(LoginRateLimiter rateLimiter) {
        return new AuthService(userAccounts, organizations, encoder, rateLimiter, properties);
    }

    private UserCredentials givenUser(UserStatus status, boolean superAdmin, Instant lockedUntil) {
        UserCredentials user =
            new UserCredentials(UUID.randomUUID(), "max@example.com", hash, status, superAdmin, lockedUntil);
        when(userAccounts.findCredentialsByEmail(user.email())).thenReturn(Optional.of(user));
        return user;
    }

    private void givenMemberships(UserCredentials user, UserMembership... memberships) {
        when(userAccounts.findActiveMemberships(user.id())).thenReturn(List.of(memberships));
    }

    private void givenActiveOrganizations(OrganizationSummary... active) {
        when(organizations.findActiveByIds(any())).thenReturn(List.of(active));
    }

    private void assertLoginFails(String email, String password, Reason reason) {
        assertThatThrownBy(() -> service.login(email, password, IP))
            .isInstanceOfSatisfying(LoginFailedException.class, e -> assertThat(e.getReason()).isEqualTo(reason));
    }
}
