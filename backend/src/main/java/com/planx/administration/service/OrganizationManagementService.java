package com.planx.administration.service;

import com.planx.auth.UserSessions;
import com.planx.organization.OrganizationAdministration;
import com.planx.organization.OrganizationDetails;
import com.planx.subscription.PlanInfo;
import com.planx.subscription.Subscriptions;
import com.planx.user.OrganizationMembers;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;
import java.util.UUID;

/** What the PlanX team (Super Admin) can do with organizations. */
@Slf4j
@Service
@RequiredArgsConstructor
public class OrganizationManagementService {

    private final OrganizationAdministration organizations;
    private final Subscriptions subscriptions;
    private final OrganizationMembers members;
    private final UserSessions sessions;

    @Transactional(readOnly = true)
    public List<ManagedOrganization> findAll() {
        List<OrganizationDetails> all = organizations.findAll();
        List<UUID> ids = all.stream().map(OrganizationDetails::id).toList();
        Map<UUID, PlanInfo> plans = subscriptions.findCurrentPlans(ids);
        Map<UUID, Long> counts = members.countActive(ids);

        return all.stream()
            .map(details -> ManagedOrganization.of(
                details, plans.get(details.id()), counts.getOrDefault(details.id(), 0L)))
            .toList();
    }

    public List<PlanInfo> findAvailablePlans() {
        return subscriptions.findAvailablePlans();
    }

    /** Creates the organization together with its plan: both or nothing. */
    @Transactional
    public ManagedOrganization create(String name, String planCode) {
        OrganizationDetails created = organizations.create(name);
        subscriptions.assignPlan(created.id(), planCode);
        log.info("Organization {} created with plan {}", created.id(), planCode);
        return withPlanAndUsers(created);
    }

    @Transactional
    public ManagedOrganization update(UUID id, String name, String planCode) {
        OrganizationDetails updated = organizations.rename(id, name);
        subscriptions.assignPlan(id, planCode);
        log.info("Organization {} updated, plan {}", id, planCode);
        return withPlanAndUsers(updated);
    }

    public ManagedOrganization activate(UUID id) {
        OrganizationDetails activated = organizations.setActive(id, true);
        log.info("Organization {} activated", id);
        return withPlanAndUsers(activated);
    }

    /**
     * Nobody can work in the organization any more, but all data stays.
     *
     * <p>Not @Transactional: the new status must be saved first. Otherwise, someone could log in again
     * after we ended their session. Users with other organizations simply log in again.
     */
    public ManagedOrganization deactivate(UUID id) {
        OrganizationDetails deactivated = organizations.setActive(id, false);
        members.findActiveUserIds(id).forEach(sessions::endAll);
        log.info("Organization {} deactivated", id);
        return withPlanAndUsers(deactivated);
    }

    private ManagedOrganization withPlanAndUsers(OrganizationDetails details) {
        List<UUID> id = List.of(details.id());
        return ManagedOrganization.of(
            details,
            subscriptions.findCurrentPlans(id).get(details.id()),
            members.countActive(id).getOrDefault(details.id(), 0L));
    }

}
