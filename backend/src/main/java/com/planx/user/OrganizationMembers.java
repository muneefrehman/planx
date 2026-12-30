package com.planx.user;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Public API of the user module: who belongs to an organization. */
public interface OrganizationMembers {

    /** Active members per organization, without open invitations. Organizations with nobody are missing. */
    Map<UUID, Long> countActive(Collection<UUID> organizationIds);

    /** The IDs of all users who can work in this organization. */
    List<UUID> findActiveUserIds(UUID organizationId);
}
