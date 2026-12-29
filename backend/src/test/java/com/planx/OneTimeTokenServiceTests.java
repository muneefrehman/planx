package com.planx;

import static org.assertj.core.api.Assertions.assertThat;

import com.planx.auth.domain.OneTimeToken;
import com.planx.auth.domain.TokenPurpose;
import com.planx.auth.repository.OneTimeTokenRepository;
import com.planx.auth.service.OneTimeTokenService;
import com.planx.user.domain.User;
import com.planx.user.repository.UserRepository;
import java.time.Duration;
import java.time.Instant;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.jdbc.core.JdbcTemplate;

/** Not @Transactional: every call runs in its own transaction, like in the real app. */
@SpringBootTest
@Import(TestcontainersConfiguration.class)
class OneTimeTokenServiceTests {

    @Autowired OneTimeTokenService service;
    @Autowired OneTimeTokenRepository tokens;
    @Autowired UserRepository users;
    @Autowired JdbcTemplate jdbc;

    private UUID userId;

    @BeforeEach
    void createUser() {
        userId = users.save(new User("link-test@example.com", "Erika Muster")).getId();
    }

    @AfterEach
    void deleteUser() {
        users.deleteById(userId); // also deletes the user's tokens
    }

    @Test
    void aLinkWorksExactlyOnce() {
        String token = service.create(userId, TokenPurpose.PASSWORD_RESET);

        assertThat(service.use(token, TokenPurpose.PASSWORD_RESET)).contains(userId);
        assertThat(service.use(token, TokenPurpose.PASSWORD_RESET)).isEmpty();
    }

    @Test
    void checkingALinkDoesNotUseItUp() {
        String token = service.create(userId, TokenPurpose.PASSWORD_RESET);

        assertThat(service.findUser(token, TokenPurpose.PASSWORD_RESET)).contains(userId);
        assertThat(service.use(token, TokenPurpose.PASSWORD_RESET)).contains(userId);
        assertThat(service.findUser(token, TokenPurpose.PASSWORD_RESET)).isEmpty();
    }

    @Test
    void onlyTheHashIsStored() {
        String token = service.create(userId, TokenPurpose.PASSWORD_RESET);

        assertThat(tokenOf(userId).getTokenHash()).hasSize(64).isNotEqualTo(token);
    }

    @Test
    void resetLinksLast30MinutesAndInvitations7Days() {
        service.create(userId, TokenPurpose.PASSWORD_RESET);
        assertThat(tokenOf(userId).getExpiresAt()).isBetween(in(Duration.ofMinutes(29)), in(Duration.ofMinutes(31)));

        tokens.delete(tokenOf(userId));
        service.create(userId, TokenPurpose.INVITATION);
        assertThat(tokenOf(userId).getExpiresAt()).isBetween(in(Duration.ofHours(167)), in(Duration.ofHours(169)));
    }

    @Test
    void anExpiredLinkDoesNotWork() {
        String token = service.create(userId, TokenPurpose.PASSWORD_RESET);
        jdbc.update("update one_time_tokens set expires_at = now() - interval '1 second' where user_id = ?", userId);

        assertThat(service.findUser(token, TokenPurpose.PASSWORD_RESET)).isEmpty();
        assertThat(service.use(token, TokenPurpose.PASSWORD_RESET)).isEmpty();
    }

    @Test
    void aLinkOnlyWorksForItsOwnPurpose() {
        String token = service.create(userId, TokenPurpose.INVITATION);

        assertThat(service.use(token, TokenPurpose.PASSWORD_RESET)).isEmpty();
        assertThat(service.use(token, TokenPurpose.INVITATION)).contains(userId);
    }

    @Test
    void aNewLinkCancelsTheOldOne() {
        String first = service.create(userId, TokenPurpose.PASSWORD_RESET);
        String second = service.create(userId, TokenPurpose.PASSWORD_RESET);

        assertThat(service.use(first, TokenPurpose.PASSWORD_RESET)).isEmpty();
        assertThat(service.use(second, TokenPurpose.PASSWORD_RESET)).contains(userId);
    }

    @Test
    void anUnknownTokenDoesNotWork() {
        assertThat(service.use("does-not-exist", TokenPurpose.PASSWORD_RESET)).isEmpty();
    }

    @Test
    void twoRequestsAtTheSameTimeCannotBothUseALink() throws Exception {
        String token = service.create(userId, TokenPurpose.PASSWORD_RESET);
        Callable<Boolean> useLink =
            () -> service.use(token, TokenPurpose.PASSWORD_RESET).isPresent();

        int successes = 0;
        try (ExecutorService threads = Executors.newFixedThreadPool(8)) {
            for (var result : threads.invokeAll(Collections.nCopies(8, useLink))) {
                if (result.get()) {
                    successes++;
                }
            }
        }

        assertThat(successes).isEqualTo(1);
    }

    private OneTimeToken tokenOf(UUID userId) {
        return tokens.findAll().stream()
            .filter(token -> token.getUserId().equals(userId))
            .findFirst()
            .orElseThrow();
    }

    private static Instant in(Duration duration) {
        return Instant.now().plus(duration);
    }
}
