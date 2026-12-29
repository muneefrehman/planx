package com.planx.user.service;

import com.planx.user.UserAccount;
import com.planx.user.UserAccounts;
import com.planx.user.UserCredentials;
import com.planx.user.UserMembership;
import com.planx.user.domain.MembershipStatus;
import com.planx.user.domain.User;
import com.planx.user.mapper.UserAccountMapper;
import com.planx.user.repository.MembershipRepository;
import com.planx.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
class UserAccountService implements UserAccounts {

    private final UserRepository users;
    private final MembershipRepository memberships;
    private final UserAccountMapper mapper;


    @Override
    public Optional<UserCredentials> findCredentialsByEmail(String email) {
        return users.findByEmailIgnoreCase(email.trim()).map(mapper::toCredentials);
    }

    @Override
    public Optional<UserAccount> findById(UUID userId) {
        return users.findById(userId).map(mapper::toAccount);
    }

    @Override
    public List<UserMembership> findActiveMemberships(UUID userId) {
        return memberships.findByUserIdAndStatus(userId, MembershipStatus.ACTIVE)
            .stream()
            .map(mapper::toMembership)
            .toList();
    }

    @Override
    @Transactional
    public void recordFailedLogin(UUID userId, int maxFailedLogins, Duration lockDuration) {
        load(userId).registerFailedLogin(maxFailedLogins, lockDuration, Instant.now());
    }

    @Override
    @Transactional
    public void recordSuccessfulLogin(UUID userId) {
        load(userId).registerSuccessfulLogin(Instant.now());
    }

    @Override
    @Transactional
    public void updatePasswordHash(UUID userId, String newPasswordHash) {
        load(userId).setPasswordHash(newPasswordHash);
    }

    @Override
    @Transactional
    public void resetPassword(UUID userId, String newPasswordHash) {
        load(userId).resetPassword(newPasswordHash);
    }

    private User load(UUID userId) {
        return users.findById(userId).orElseThrow(() -> new IllegalArgumentException("User not found" + userId));
    }
}
