package com.planx.auth.service;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class PasswordPolicyTests {

    private final PasswordPolicy policy = new PasswordPolicy();

    @Test
    void acceptsALongPasswordWithoutSpecialCharacters() {
        assertThatCode(() -> policy.check("lampe regen fahrrad")).doesNotThrowAnyException();
    }

    @Test
    void rejectsPasswordsThatAreTooShortOrTooLong() {
        assertThatThrownBy(() -> policy.check("kurz-aber-x"))
            .isInstanceOf(WeakPasswordException.class)
            .hasMessageContaining("mindestens 12 Zeichen");
        assertThatThrownBy(() -> policy.check("abcdefgh".repeat(17)))
            .isInstanceOf(WeakPasswordException.class)
            .hasMessageContaining("höchstens 128 Zeichen");
    }

    @ParameterizedTest
    @ValueSource(strings = {"Passwort1234", "WILLKOMMEN123", "aaaaaaaaaaaaaa", "121212121212"})
    void rejectsPasswordsThatAreEasyToGuess(String password) {
        assertThatThrownBy(() -> policy.check(password))
            .isInstanceOf(WeakPasswordException.class)
            .hasMessageContaining("zu leicht zu erraten");
    }
}
