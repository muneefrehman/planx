package com.planx.auth.service;

/** No such invitation, or it belongs to someone else, was accepted or withdrawn. Becomes HTTP 404. */
public class InvitationNotFoundException extends RuntimeException {}
