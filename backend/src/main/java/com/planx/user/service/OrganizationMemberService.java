package com.planx.user.service;

import com.planx.user.OrganizationMembers;
import com.planx.user.repository.MembershipRepository;
import com.planx.user.repository.MembershipRepository.MemberCount;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
class OrganizationMemberService implements OrganizationMembers {

    private final MembershipRepository memberships;

    @Override
    public Map<UUID, Long> countActive(Collection<UUID> organizationIds) {
        return memberships.countActive(organizationIds).stream()
            .collect(Collectors.toMap(MemberCount::getOrganizationId, MemberCount::getMembers));
    }

    @Override
    public List<UUID> findActiveUserIds(UUID organizationId) {
        return memberships.findActiveUserIds(organizationId);
    }

}
