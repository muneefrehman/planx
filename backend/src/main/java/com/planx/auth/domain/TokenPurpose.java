package com.planx.auth.domain;

/** What a one-time link may be used for. A link for one purpose never works for the other. */
public enum TokenPurpose {

    PASSWORD_RESET,
    INVITATION

}
