package com.planx.auth.service;

/** Login was refused. The controller turns the reason into a German message (10.10). */
public class LoginFailedException extends RuntimeException{

    public enum Reason {
        /** Unknown email, wrong password or inactive account: deliberately the same answer. */
        INVALID_CREDENTIALS,
        /** Too many wrong passwords; the account is locked for a while. */
        ACCOUNT_LOCKED,
        /** Correct password, but no active organization to work in. */
        NO_ACTIVE_ORGANIZATION
    }

    private final Reason reason;

    public LoginFailedException(Reason reason) {
        super("Login failed: " + reason);
        this.reason = reason;
    }

    public Reason getReason() {
        return reason;
    }

}
