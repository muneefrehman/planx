package com.planx.auth.config;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class PasswordConfigTests {

    private final PasswordEncoder encoder = new PasswordConfig().passwordEncoder();

    @Test
    void hashesWithArgon2id() {
        String hash = encoder.encode("Sicheres-Passwort-123");

        assertThat(hash).startsWith("{argon2}$argon2id$");
        assertThat(hash).doesNotContain("Sicheres-Passwort-123");
    }

    @Test
    void acceptsCorrectAndRejectsWrongPassword() {
        String hash = encoder.encode("Sicheres-Passwort-123");

        assertThat(encoder.matches("Sicheres-Passwort-123", hash)).isTrue();
        assertThat(encoder.matches("falsches-passwort", hash)).isFalse();
    }

    @Test
    void samePasswordGivesDifferentHashes() {
        assertThat(encoder.encode("gleich")).isNotEqualTo(encoder.encode("gleich"));
    }

}
