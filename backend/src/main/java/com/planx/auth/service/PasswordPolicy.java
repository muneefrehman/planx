package com.planx.auth.service;

import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Collectors;

/** Rules for new passwords: long enough and not easy to guess. No forced special characters. */
@Component
class PasswordPolicy {

    private static final int MIN_LENGTH = 12;
    private static final int MAX_LENGTH = 128;
    private static final int MIN_DIFFERENT_CHARACTERS = 5;

    private final Set<String> commonPasswords = loadCommonPasswords();

    void check(String password) {
        if (password.length() < MIN_LENGTH) {
            throw new WeakPasswordException("Das Passwort muss mindestens " + MIN_LENGTH + " Zeichen lang sein.");
        }
        if (password.length() > MAX_LENGTH) {
            throw new WeakPasswordException("Das Passwort darf höchstens " + MAX_LENGTH + " Zeichen lang sein.");
        }
        String lowerCase = password.toLowerCase(Locale.ROOT);
        if (commonPasswords.contains(lowerCase) || lowerCase.chars().distinct().count() < MIN_DIFFERENT_CHARACTERS) {
            throw new WeakPasswordException("Dieses Passwort ist zu leicht zu erraten. Bitte wählen Sie ein anderes.");
        }
    }

    private static Set<String> loadCommonPasswords() {
        try {
            return new ClassPathResource("common-passwords.txt")
                .getContentAsString(StandardCharsets.UTF_8)
                .lines()
                .map(line -> line.trim().toLowerCase(Locale.ROOT))
                .filter(line -> !line.isEmpty() && !line.startsWith("#"))
                .collect(Collectors.toUnmodifiableSet());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

}
