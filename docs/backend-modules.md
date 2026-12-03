# Backend modules

Each feature is a module: one top-level package under `com.planx`.
Runtime: Java 21 (Temurin), Spring Boot 4.

## Layout of a module

```
com.planx.<feature>/
├── package-info.java      # what this module is for
├── <Feature>Service.java  # PUBLIC API: the only class other modules may call
├── <Something>Event.java  # PUBLIC events other modules may listen to
├── web/                   # controllers + request/response DTOs (records)
├── service/               # business logic (internal)
├── domain/                # JPA entities, enums
├── repository/            # Spring Data repositories
└── mapper/                # MapStruct mappers
```

Anything in a sub-package is **internal**. Other modules may only use classes in the module's root package. `ModularityTests` fails the build if this rule is broken.

## How modules communicate

1. **Direct call** to another module's public `<Feature>Service`, when you need an answer now.
2. **Application events**, when something happened and others may react (preferred).
   Example: `calendar` publishes `EventCreatedEvent`, `notification` listens.

## Adding a new feature

1. Create `com.planx.<feature>` with a `package-info.java`.
2. Add sub-packages as you need them, following the layout above.
3. Add Flyway migrations as `V<n>__<feature>_<description>.sql`.
4. Run `./mvnw verify`: `ModularityTests` checks the boundaries.

`shared` is the only open module. Keep it to infrastructure (security, tenancy, config, errors), never business logic.
