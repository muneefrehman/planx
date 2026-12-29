package com.planx.auth.service;

/** An organization sent too many invitations in a short time. Becomes HTTP 429. */
public class TooManyInvitationsException extends RuntimeException {}
