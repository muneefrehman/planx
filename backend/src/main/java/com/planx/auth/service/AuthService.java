package com.planx.auth.service;

import com.planx.auth.config.AuthProperties;
import com.planx.organization.OrganizationSummary;
import com.planx.organization.Organizations;
import com.planx.shared.security.PlanxPrincipal;
import com.planx.user.*;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * The login rules. Knows nothing about cookies or HTTP: the controller (10.10) stores the
 * returned principal in the session. A native app could later use the same service.
 *
 * <p>Deliberately not @Transactional: a failed login must still save the failed-attempt
 * counter, even though we throw an exception afterwards.
 */
@Service
public class AuthService {

    private final UserAccounts userAccounts;
    private final Organizations organizations;
    private final PasswordEncoder passwordEncoder;
    private final LoginRateLimiter rateLimiter;
    private final AuthProperties properties;
    private final UserInvitations userInvitations;

    /** Checked against when the email is unknown, so that case takes as long as a wrong password. */
    private final String dummyHash;

    AuthService(
        UserAccounts userAccounts,
        UserInvitations userInvitations,
        Organizations organizations,
        PasswordEncoder passwordEncoder,
        LoginRateLimiter rateLimiter,
        AuthProperties properties
    ) {
        this.userAccounts = userAccounts;
        this.userInvitations = userInvitations;
        this.organizations = organizations;
        this.passwordEncoder = passwordEncoder;
        this.rateLimiter = rateLimiter;
        this.properties = properties;
        this.dummyHash = passwordEncoder.encode("planx-timing-dummy-password");
    }

    /** Checks email and password and decides which organization the session starts with. */
    public LoginResult login(String email, String password, String clientIp) {
        if (!rateLimiter.tryAcquire(clientIp)) {
            throw new TooManyLoginAttemptsException();
        }

        UserCredentials user = userAccounts.findCredentialsByEmail(email).orElse(null);
        if (user == null) {
            passwordEncoder.matches(password, dummyHash);
            throw new LoginFailedException(LoginFailedException.Reason.INVALID_CREDENTIALS);
        }

        if (user.isLockedAt(Instant.now())) {
            throw new LoginFailedException(LoginFailedException.Reason.ACCOUNT_LOCKED);
        }

        if (!passwordEncoder.matches(password, user.passwordHash())) {
            userAccounts.recordFailedLogin(user.id(), properties.maxFailedLogins(), properties.lockDuration());
            throw new LoginFailedException(LoginFailedException.Reason.INVALID_CREDENTIALS);
        }

        if (user.status() != UserStatus.ACTIVE) {
            throw new LoginFailedException(LoginFailedException.Reason.INVALID_CREDENTIALS);
        }

        userAccounts.recordSuccessfulLogin(user.id());
        if (passwordEncoder.upgradeEncoding(user.passwordHash())) {
            userAccounts.updatePasswordHash(user.id(), passwordEncoder.encode(password));
        }

        List<OrganizationOption> options = activeOrganizations(user.id());
        PlanxPrincipal principal = new PlanxPrincipal(user.id(), user.email(), user.superAdmin(), null, null);

        if (options.size() == 1) {
            OrganizationOption only = options.getFirst();
            principal = principal.withOrganization(only.id(), only.role());
        } else if (options.isEmpty() && !user.superAdmin() && userInvitations.findOpenByUser(user.id()).isEmpty()) {
            throw new LoginFailedException(LoginFailedException.Reason.NO_ACTIVE_ORGANIZATION);
        }
        return new LoginResult(principal, options);
    }

    /** Switches the session to another organization, after checking the user really belongs to it. */
    public PlanxPrincipal selectOrganization(PlanxPrincipal current, UUID organizationId) {
        return activeOrganizations(current.userId()).stream()
            .filter(option -> option.id().equals(organizationId))
            .findFirst()
            .map(option -> current.withOrganization(option.id(), option.role()))
            .orElseThrow(OrganizationNotAvailableException::new);
    }

    /** Organizations where both the membership and the organization itself are active, sorted by name. */
    public List<OrganizationOption> activeOrganizations(UUID userId) {
        List<UserMembership> memberships = userAccounts.findActiveMemberships(userId);
        if (memberships.isEmpty()) {
            return List.of();
        }

        Map<UUID, OrganizationSummary> activeById = organizations
            .findActiveByIds(memberships.stream().map(UserMembership::organizationId).toList())
            .stream()
            .collect(Collectors.toMap(OrganizationSummary::id, Function.identity()));

        return memberships.stream()
            .filter(membership -> activeById.containsKey(membership.organizationId()))
            .map(membership -> new OrganizationOption(
                membership.organizationId(),
                activeById.get(membership.organizationId()).name(),
                membership.role()))
            .sorted(Comparator.comparing(OrganizationOption::name, String.CASE_INSENSITIVE_ORDER))
            .toList();
    }

}
