package com.planx.auth.service;

import java.util.List;

/** What the page behind an invitation link shows before the person chooses a password. */
public record InvitationLink(String email, List<String> organizationNames) {}
