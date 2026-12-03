/**
 * Shared infrastructure used by all modules: security, tenancy, config, error handling.
 * Keep this small: no business logic belongs here.
 */
@org.springframework.modulith.ApplicationModule(
    type = org.springframework.modulith.ApplicationModule.Type.OPEN
)
package com.planx.shared;
