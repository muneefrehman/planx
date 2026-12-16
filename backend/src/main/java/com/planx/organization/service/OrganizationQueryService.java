package com.planx.organization.service;

import com.planx.organization.OrganizationSummary;
import com.planx.organization.Organizations;
import com.planx.organization.domain.OrganizationStatus;
import com.planx.organization.mapper.OrganizationMapper;
import com.planx.organization.repository.OrganizationRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Collection;
import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
class OrganizationQueryService implements Organizations {

    private final OrganizationRepository organizations;
    private final OrganizationMapper mapper;


    @Override
    public List<OrganizationSummary> findActiveByIds(Collection<UUID> ids) {
        if (ids.isEmpty()) {
            return List.of();
        }
        return organizations.findByIdInAndStatus(ids, OrganizationStatus.ACTIVE)
            .stream()
            .map(mapper::toSummary)
            .toList();
    }
}
