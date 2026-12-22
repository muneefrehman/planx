package com.planx.user.domain;

import com.planx.shared.persistence.BaseEntity;
import com.planx.shared.security.MembershipRole;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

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

    public Membership(UUID organizationId, User user, MembershipRole role) {
        this.organizationId = organizationId;
        this.user = user;
        this.role = role;
    }

}
