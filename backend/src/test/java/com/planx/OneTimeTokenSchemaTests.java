package com.planx;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.planx.auth.domain.OneTimeToken;
import com.planx.auth.domain.TokenPurpose;
import com.planx.auth.repository.OneTimeTokenRepository;
import com.planx.user.domain.User;
import com.planx.user.repository.UserRepository;
import java.time.Duration;
import java.time.Instant;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.transaction.annotation.Transactional;

/** Checks the rules of the one_time_tokens table against a real Postgres (Testcontainers). */
@SpringBootTest
@Import(TestcontainersConfiguration.class)
@Transactional // every test is rolled back afterwards
class OneTimeTokenSchemaTests {

    private static final String HASH = "a".repeat(64);

    @Autowired OneTimeTokenRepository tokens;
    @Autowired UserRepository users;

    private User user;

    @BeforeEach
    void createUser() {
        user = users.saveAndFlush(new User("token-test@example.com", "Erika Muster"));
    }

    @Test
    void storesATokenAndFindsItByHash() {
        tokens.saveAndFlush(newToken(HASH));

        OneTimeToken found = tokens.findByTokenHash(HASH).orElseThrow();
        assertThat(found.getUserId()).isEqualTo(user.getId());
        assertThat(found.getPurpose()).isEqualTo(TokenPurpose.PASSWORD_RESET);
        assertThat(found.getUsedAt()).isNull();
    }

    @Test
    void theSameHashCannotBeStoredTwice() {
        tokens.saveAndFlush(newToken(HASH));

        assertThatThrownBy(() -> tokens.saveAndFlush(newToken(HASH)))
            .isInstanceOf(DataIntegrityViolationException.class);
    }

    @Test
    void somethingThatIsNotASha256HashIsRejected() {
        assertThatThrownBy(() -> tokens.saveAndFlush(newToken("a-raw-token")))
            .isInstanceOf(DataIntegrityViolationException.class);
    }

    @Test
    void deletingAUserDeletesTheirTokens() {
        tokens.saveAndFlush(newToken(HASH));

        users.delete(user);
        users.flush();

        assertThat(tokens.findByTokenHash(HASH)).isEmpty();
    }

    private OneTimeToken newToken(String hash) {
        return new OneTimeToken(
            user.getId(), TokenPurpose.PASSWORD_RESET, hash, Instant.now().plus(Duration.ofMinutes(30)));
    }
}
