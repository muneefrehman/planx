package com.planx.administration.web;

import com.planx.administration.service.ManagedOrganization;
import com.planx.administration.service.OrganizationManagementService;
import com.planx.subscription.PlanInfo;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.UUID;

/** Only for PlanX team. SecurityConfig protects /api/admin/** as well. */
@RestController
@RequestMapping("/api/admin")
@PreAuthorize("hasRole('SUPER_ADMIN')")
@RequiredArgsConstructor
class OrganizationManagementController {

    private final OrganizationManagementService service;

    @GetMapping("/plans")
    List<PlanInfo> plans() {
        return service.findAvailablePlans();
    }

    @GetMapping("/organizations")
    List<ManagedOrganization> list() {
        return service.findAll();
    }

    @PostMapping("/organizations")
    @ResponseStatus(HttpStatus.CREATED)
    ManagedOrganization create(@Valid @RequestBody OrganizationRequest body) {
        return service.create(body.name(), body.planCode());
    }

    @PutMapping("/organizations/{id}")
    ManagedOrganization update(@PathVariable UUID id, @Valid @RequestBody OrganizationRequest body) {
        return service.update(id, body.name(), body.planCode());
    }

    @PostMapping("/organizations/{id}/activate")
    ManagedOrganization activate(@PathVariable UUID id) {
        return service.activate(id);
    }

    @PostMapping("/organizations/{id}/deactivate")
    ManagedOrganization deactivate(@PathVariable UUID id) {
        return service.deactivate(id);
    }

}
