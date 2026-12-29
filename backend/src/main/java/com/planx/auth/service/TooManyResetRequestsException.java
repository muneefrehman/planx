package com.planx.auth.service;

/** Too many password reset requests from one IP address. Becomes HTTP 429. */
public class TooManyResetRequestsException extends RuntimeException {

    public TooManyResetRequestsException() {
        super("Too many password reset requests");
    }
}
