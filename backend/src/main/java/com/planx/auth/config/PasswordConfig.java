package com.planx.auth.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.argon2.Argon2PasswordEncoder;
import org.springframework.security.crypto.password.DelegatingPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.util.Map;

@Configuration
class PasswordConfig {

    /** Argon2id with the OWASP recommended minimum: 19 MiB memory, 2 iterations, parallelism 1. */
    static final String CURRENT_ENCODER = "argon2";

    @Bean
    PasswordEncoder passwordEncoder() {
        PasswordEncoder argon2 = new Argon2PasswordEncoder(
            16,
            32,
            1,
            19 * 1024,
            2
        );

        return new DelegatingPasswordEncoder(CURRENT_ENCODER, Map.of(CURRENT_ENCODER, argon2));
    }

}
