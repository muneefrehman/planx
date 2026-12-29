package com.planx.user.domain;

import com.planx.shared.persistence.BaseEntity;
import com.planx.shared.security.MembershipRole;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "memberships")
@Getter
@Setter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class Membership extends BaseEntity {

    // Belongs to the organization module: referenced by id only (see docs/database.md)
    @Column(nullable = false)
    private UUID organizationId;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id")
    private User user;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private MembershipRole role;

    private String jobTitle;
    private String employeeNumber;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private MembershipStatus status = MembershipStatus.ACTIVE;

    private Instant invitationExpiresAt;

    public Membership(UUID organizationId, User user, MembershipRole role) {
        this.organizationId = organizationId;
        this.user = user;
        this.role = role;
    }

    /** A membership that gives no access until the person accepts it. */
    public static Membership invited(UUID organizationId, User user, MembershipRole role, Instant expiresAt) {
        Membership membership = new Membership(organizationId, user, role);
        membership.status = MembershipStatus.INVITED;
        membership.invitationExpiresAt = expiresAt;
        return membership;
    }

    public boolean isOpenInvitationAt(Instant now) {
        return status == MembershipStatus.INVITED && now.isBefore(invitationExpiresAt);
    }

    public void acceptInvitation() {
        status = MembershipStatus.ACTIVE;
        invitationExpiresAt = null;
    }

}
