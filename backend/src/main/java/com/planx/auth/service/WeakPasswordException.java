package com.planx.auth.service;

/** The new password breaks a rule. The message is German and shown to the user. Becomes HTTP 400. */
public class WeakPasswordException extends RuntimeException {

    public WeakPasswordException(String message) {
        super(message);
    }
}
