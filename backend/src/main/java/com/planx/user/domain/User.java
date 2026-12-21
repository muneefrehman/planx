package com.planx.user.domain;

import com.planx.shared.persistence.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.Locale;
import java.util.UUID;

@Entity
@Table(name = "users")
@Getter
@Setter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class User extends BaseEntity {

    @Column(nullable = false)
    private String email;

    /** UUID subject issued by Supabase Auth; null until an invited user activates their account. */
    @Column(name = "auth_subject", unique = true)
    private UUID authSubject;

    @Column(nullable = false)
    private String fullName;


    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private UserStatus status = UserStatus.INVITED;

    private Instant lastLoginAt;

    public User(String email, String fullName) {
        this.email = normalizeEmail(email);
        this.fullName = fullName;
    }

    public void setAuthSubject(UUID authSubject) {
        this.authSubject = authSubject;
    }

    public void setEmail(String email) {
        this.email = normalizeEmail(email);
    }

    // Always store e-mails trimmed and in lower case
    private static String normalizeEmail(String email) {
        return email.trim().toLowerCase(Locale.ROOT);
    }

}
