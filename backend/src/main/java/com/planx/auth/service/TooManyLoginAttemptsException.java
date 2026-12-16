package com.planx.auth.service;

/** Too many login attempts from one IP address. Becomes HTTP 429 (10.10). */
public class TooManyLoginAttemptsException extends RuntimeException {

    public TooManyLoginAttemptsException() {
        super("Too many login attempts");
    }

}
