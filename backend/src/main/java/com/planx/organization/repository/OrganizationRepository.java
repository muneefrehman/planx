package com.planx.organization.repository;

import com.planx.organization.domain.Organization;
import com.planx.organization.domain.OrganizationStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface OrganizationRepository extends JpaRepository<Organization, UUID> {

    List<Organization> findByIdInAndStatus(Collection<UUID> ids, OrganizationStatus status);

    Optional<Organization> findFirstByNameIgnoreCase(String name);

}
