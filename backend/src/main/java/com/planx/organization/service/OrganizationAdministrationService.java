package com.planx.organization.service;

import com.planx.organization.OrganizationAdministration;
import com.planx.organization.OrganizationDetails;
import com.planx.organization.OrganizationNameTakenException;
import com.planx.organization.OrganizationNotFoundException;
import com.planx.organization.domain.Organization;
import com.planx.organization.domain.OrganizationStatus;
import com.planx.organization.repository.OrganizationRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Comparator;
import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class OrganizationAdministrationService implements OrganizationAdministration {

    private final OrganizationRepository organizations;

    @Override
    public List<OrganizationDetails> findAll() {
        return organizations.findAll().stream()
            .map(OrganizationAdministrationService::toDetails)
            .sorted(Comparator.comparing(OrganizationDetails::name, String.CASE_INSENSITIVE_ORDER))
            .toList();
    }

    @Override
    @Transactional
    public OrganizationDetails create(String name) {
        String trimmed = name.trim();
        if (organizations.findFirstByNameIgnoreCase(trimmed).isPresent()) {
            throw new OrganizationNameTakenException();
        }
        return toDetails(organizations.saveAndFlush(new Organization(trimmed)));
    }

    @Override
    @Transactional
    public OrganizationDetails rename(UUID id, String name) {
        String trimmed = name.trim();
        Organization organization = load(id);
        organizations
            .findFirstByNameIgnoreCase(trimmed)
            .filter(other -> !other.getId().equals(id))
            .ifPresent(other -> {
                throw new OrganizationNameTakenException();
            });
        organization.setName(trimmed);
        return toDetails(organization);
    }

    @Override
    @Transactional
    public OrganizationDetails setActive(UUID id, boolean active) {
        Organization organization = load(id);
        organization.setStatus(active ? OrganizationStatus.ACTIVE : OrganizationStatus.SUSPENDED);
        return toDetails(organization);
    }

    private Organization load(UUID id) {
        return organizations.findById(id).orElseThrow(OrganizationNotFoundException::new);
    }

    private static OrganizationDetails toDetails(Organization organization) {
        return new OrganizationDetails(
            organization.getId(),
            organization.getName(),
            organization.getStatus() == OrganizationStatus.ACTIVE,
            organization.getCreatedAt());
    }

}
