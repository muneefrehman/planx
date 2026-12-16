package com.planx.organization;

import java.util.Collection;
import java.util.List;

/** Public API of the organization module. */
public interface Organizations {

    /** Return only the organizations with the given IDs that are active. */
    List<OrganizationSummary> findActiveByIds(Collection<java.util.UUID> ids);

}
