package com.planx.user;

import lombok.Getter;

/** This person can't be invited to this organization. */
@Getter
public class InvitationNotPossibleException extends RuntimeException {

    private final Reason reason;

    public InvitationNotPossibleException(Reason reason) {
        super("Invitation not possible: " + reason);
        this.reason = reason;
    }

    public enum Reason {
        ALREADY_INVITED,
        ALREADY_MEMBER,
        /** The person is a member, but was disabled in this organization. */
        MEMBERSHIP_DISABLED,
        /** The PlanX team disabled the whole account. */
        ACCOUNT_DISABLED
    }
}
