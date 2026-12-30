package com.planx.subscription.repository;

import com.planx.subscription.domain.Subscription;
import com.planx.subscription.domain.SubscriptionStatus;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.UUID;

public interface SubscriptionRepository extends JpaRepository<Subscription, UUID> {

    List<Subscription> findByOrganizationId(UUID organizationId);

    @EntityGraph(attributePaths = "plan") // loads the plans in the same query
    List<Subscription> findByOrganizationIdInAndStatusIn(
        Collection<UUID> organizationIds, Collection<SubscriptionStatus> statuses);

}
