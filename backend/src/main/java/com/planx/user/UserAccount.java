package com.planx.user;

import java.util.UUID;

/** A user as other modules may see it. Never contains the password hash. */
public record UserAccount(UUID id, String email, String fullName, UserStatus status, boolean superAdmin) {}
