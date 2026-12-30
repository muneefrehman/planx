package com.planx.user.domain;

import com.planx.shared.persistence.BaseEntity;
import com.planx.user.UserStatus;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Duration;
import java.time.Instant;
import java.util.Locale;

@Entity
@Table(name = "users")
@Getter
@Setter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class User extends BaseEntity {

    @Column(nullable = false)
    private String email;

    @Column(nullable = false)
    private String fullName;

    private String passwordHash;

    @Column(name = "is_super_admin", nullable = false)
    private boolean superAdmin;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private UserStatus status = UserStatus.INVITED;

    private Instant lastLoginAt;

    @Column(name = "failed_login_attempts", nullable = false)
    private int failedLoginAttempts;

    @Column(name = "locked_until")
    private Instant lockedUntil;

    public User(String email, String fullName) {
        this.email = normalizeEmail(email);
        this.fullName = fullName;
    }

    public void setEmail(String email) {
        this.email = normalizeEmail(email);
    }

    // Always store e-mails trimmed and in lower case
    private static String normalizeEmail(String email) {
        return email.trim().toLowerCase(Locale.ROOT);
    }

    public boolean isLockedAt(Instant now) {
        return lockedUntil != null && lockedUntil.isAfter(now);
    }

    /** Counts a wrong password; locks the account once the limit is reached. */
    public void registerFailedLogin(int maxFailedLogins, Duration lockDuration, Instant now) {
        failedLoginAttempts++;
        if (failedLoginAttempts >= maxFailedLogins) {
            lockedUntil = now.plus(lockDuration);
            failedLoginAttempts = 0; // after the lock expires, the user gets a fresh set of attempts
        }
    }

    public void registerSuccessfulLogin(Instant now) {
        failedLoginAttempts = 0;
        lockedUntil = null;
        lastLoginAt = now;
    }

    /** The user proved who they are via the e-mail link, so a login lock ends as well. */
    public void resetPassword(String newPasswordHash) {
        passwordHash = newPasswordHash;
        failedLoginAttempts = 0;
        lockedUntil = null;
    }

    /** An invited person chose their name and password: from now on they can log in. */
    public void activate(String newFullName, String newPasswordHash) {
        fullName = newFullName;
        passwordHash = newPasswordHash;
        status = UserStatus.ACTIVE;
    }

}
