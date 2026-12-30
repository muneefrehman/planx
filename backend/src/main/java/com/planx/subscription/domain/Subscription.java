package com.planx.subscription.domain;

import com.planx.shared.persistence.BaseEntity;
import jakarta.persistence.*;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "subscriptions")
@Getter
@Setter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class Subscription extends BaseEntity {

    // Belongs to the organization module: referenced by id only
    @Column(nullable = false)
    private UUID organizationId;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "plan_id")
    private Plan plan;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private SubscriptionStatus status = SubscriptionStatus.TRIAL;

    @Column(nullable = false)
    private Instant startedAt = Instant.now();

    private Instant expiresAt;

    public Subscription(UUID organizationId, Plan plan) {
        this.organizationId = organizationId;
        this.plan = plan;
    }

    /** Ends this subscription now, e.g. because the organization gets another plan. */
    public void end() {
        status = SubscriptionStatus.CANCELLED;
        expiresAt = Instant.now();
    }

}
