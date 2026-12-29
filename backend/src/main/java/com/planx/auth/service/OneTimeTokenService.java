package com.planx.auth.service;

import com.planx.auth.config.LinkProperties;
import com.planx.auth.domain.OneTimeToken;
import com.planx.auth.domain.TokenPurpose;
import com.planx.auth.repository.OneTimeTokenRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.HexFormat;
import java.util.Optional;
import java.util.UUID;

/** Creates and checks the tokens inside the links we send by e-mail. */
@Service
public class OneTimeTokenService {

    private static final int TOKEN_BYTES = 32; // 256 bits: impossible to guess

    private final SecureRandom random = new SecureRandom();
    private final OneTimeTokenRepository tokens;
    private final LinkProperties properties;

    OneTimeTokenService(OneTimeTokenRepository tokens, LinkProperties properties) {
        this.tokens = tokens;
        this.properties = properties;
    }

    /**
     * Creates a new token and cancels the user's earlier ones with the same purpose.
     *
     * @return the token for the link. It can't be read again later; we only store its hash.
     */
    @Transactional
    public String create(UUID userId, TokenPurpose purpose) {
        tokens.deleteAllOf(userId, purpose);

        String token = newToken();
        tokens.save(new OneTimeToken(userId, purpose, hash(token), Instant.now().plus(validity(purpose))));
        return token;
    }

    /** Whose link is this? Empty if it is unknown, expired, already used or for another purpose. */
    @Transactional(readOnly = true)
    public Optional<UUID> findUser(String token, TokenPurpose purpose) {
        return tokens.findByTokenHash(hash(token))
            .filter(found -> found.isUsable(purpose, Instant.now()))
            .map(OneTimeToken::getUserId);
    }

    /**
     * Like {@link #findUser}, but also uses up the link.
     *
     * Call this in the same transaction as the change it allows: if that change fails, the link stays valid.
     */
    @Transactional
    public Optional<UUID> use(String token, TokenPurpose purpose) {
        Optional<OneTimeToken> usable = tokens.findWithLockByTokenHash(hash(token))
            .filter(found -> found.isUsable(purpose, Instant.now()));
        usable.ifPresent(found -> found.markUsed(Instant.now()));
        return usable.map(OneTimeToken::getUserId);
    }

    private Duration validity(TokenPurpose purpose) {
        return switch (purpose) {
            case PASSWORD_RESET -> properties.passwordResetValidity();
            case INVITATION -> properties.invitationValidity();
        };
    }

    private String newToken() {
        byte[] bytes = new byte[TOKEN_BYTES];
        random.nextBytes(bytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    private static String hash(String token) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(token.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 is not available", e);
        }
    }

}
