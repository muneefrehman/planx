package com.planx.auth.service;

/** The user has no active membership in the requested organization. Becomes HTTP 403 (10.10). */
public class OrganizationNotAvailableException extends RuntimeException {

    public OrganizationNotAvailableException() {
        super("Organization not available for this user");
    }

}
