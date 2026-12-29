package com.planx.auth.service;

/** The link is unknown, expired or already used. Becomes HTTP 410. */
public class InvalidLinkException extends RuntimeException {

    public InvalidLinkException() {
        super("Invalid link");
    }

}
