package com.planx.subscription;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Public API of the subscription module. */
public interface Subscriptions {

    /** The plans we offer, smallest first. */
    List<PlanInfo> findAvailablePlans();

    /** The current plan per organization. Organizations without a plan are missing in the map. */
    Map<UUID, PlanInfo> findCurrentPlans(Collection<UUID> organizationIds);

    /**
     * Gives an organization this plan from now on. The previous subscription stays as history.
     *
     * @throws PlanNotFoundException if the plan is unknown or not offered anymore
     */
    void assignPlan(UUID organizationId, String planCode);

}
