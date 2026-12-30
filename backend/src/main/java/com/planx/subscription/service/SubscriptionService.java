package com.planx.subscription.service;

import com.planx.subscription.PlanInfo;
import com.planx.subscription.PlanNotFoundException;
import com.planx.subscription.Subscriptions;
import com.planx.subscription.domain.Plan;
import com.planx.subscription.domain.Subscription;
import com.planx.subscription.domain.SubscriptionStatus;
import com.planx.subscription.repository.PlanRepository;
import com.planx.subscription.repository.SubscriptionRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
class SubscriptionService implements Subscriptions {

    /** The database allows only one of these per organization (subscriptions_one_current_per_org_idx). */
    private static final Set<SubscriptionStatus> CURRENT =
        Set.of(SubscriptionStatus.TRIAL, SubscriptionStatus.ACTIVE, SubscriptionStatus.PAST_DUE);

    private final PlanRepository plans;
    private final SubscriptionRepository subscriptions;

    @Override
    public List<PlanInfo> findAvailablePlans() {
        return plans.findByActiveTrue().stream()
            .sorted(Comparator.comparing(Plan::getMaxUsers, Comparator.nullsLast(Comparator.naturalOrder())))
            .map(SubscriptionService::toInfo)
            .toList();
    }

    @Override
    public Map<UUID, PlanInfo> findCurrentPlans(Collection<UUID> organizationIds) {
        return subscriptions.findByOrganizationIdInAndStatusIn(organizationIds, CURRENT).stream()
            .collect(Collectors.toMap(
                Subscription::getOrganizationId, subscription -> toInfo(subscription.getPlan())));
    }

    @Override
    @Transactional
    public void assignPlan(UUID organizationId, String planCode) {
        List<Subscription> current =
            subscriptions.findByOrganizationIdInAndStatusIn(List.of(organizationId), CURRENT);
        if (current.stream().anyMatch(s -> s.getPlan().getCode().equals(planCode))) {
            return; // already on this plan
        }

        Plan plan = plans.findByCode(planCode).filter(Plan::isActive).orElseThrow(PlanNotFoundException::new);
        current.forEach(Subscription::end);
        subscriptions.flush(); // end the old one before the new one is inserted: only one may be current

        Subscription next = new Subscription(organizationId, plan);
        next.setStatus(SubscriptionStatus.ACTIVE);
        subscriptions.save(next);
    }

    private static PlanInfo toInfo(Plan plan) {
        return new PlanInfo(plan.getCode(), plan.getName(), plan.getMaxUsers());
    }

}
