package com.planx.organization.mapper;

import com.planx.organization.OrganizationSummary;
import com.planx.organization.domain.Organization;
import org.mapstruct.Mapper;

@Mapper
public interface OrganizationMapper {

    OrganizationSummary toSummary(Organization organization);

}
