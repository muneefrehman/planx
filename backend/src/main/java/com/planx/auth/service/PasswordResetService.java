package com.planx.auth.service;

import com.planx.auth.domain.TokenPurpose;
import com.planx.user.UserAccounts;
import com.planx.user.UserStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.session.FindByIndexNameSessionRepository;
import org.springframework.session.Session;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Duration;
import java.util.Locale;
import java.util.UUID;

/** "Passwort vergessen?": request a link, check it, choose a new password. */
@Service
public class PasswordResetService {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final LoginRateLimiter requestsPerIp = new LoginRateLimiter(10, WINDOW, Clock.systemUTC());
    private final LoginRateLimiter requestsPerEmail = new LoginRateLimiter(3, WINDOW, Clock.systemUTC());

    private final PasswordResetMailer mailer;
    private final OneTimeTokenService tokens;
    private final PasswordPolicy passwordPolicy;
    private final PasswordEncoder passwordEncoder;
    private final UserAccounts userAccounts;
    private final FindByIndexNameSessionRepository<? extends Session> sessions;

    PasswordResetService(
        PasswordResetMailer mailer,
        OneTimeTokenService tokens,
        PasswordPolicy passwordPolicy,
        PasswordEncoder passwordEncoder,
        UserAccounts userAccounts,
        FindByIndexNameSessionRepository<? extends Session> sessions) {
        this.mailer = mailer;
        this.tokens = tokens;
        this.passwordPolicy = passwordPolicy;
        this.passwordEncoder = passwordEncoder;
        this.userAccounts = userAccounts;
        this.sessions = sessions;
    }

    /** Never tells the caller whether the account exists. */
    public void request(String email, String clientIp) {
        if (!requestsPerIp.tryAcquire(clientIp)) {
            throw new TooManyResetRequestsException();
        }
        // Silently: nobody can flood a mailbox, and the answer stays the same
        if (requestsPerEmail.tryAcquire(email.trim().toLowerCase(Locale.ROOT))) {
            mailer.sendLink(email);
        }
    }

    /** Lets the page show "link expired" before the user types a password. */
    public void check(String token) {
        tokens.findUser(token, TokenPurpose.PASSWORD_RESET).orElseThrow(InvalidLinkException::new);
    }

    /** All or nothing: if anything fails, the old password and the link stay valid. */
    @Transactional
    public void confirm(String token, String newPassword) {
        passwordPolicy.check(newPassword);

        UUID userId = tokens.use(token, TokenPurpose.PASSWORD_RESET)
            .flatMap(userAccounts::findById)
            .filter(user -> user.status() == UserStatus.ACTIVE) // may have been disabled since the request
            .orElseThrow(InvalidLinkException::new)
            .id();

        userAccounts.resetPassword(userId, passwordEncoder.encode(newPassword));
        endAllSessions(userId);
    }

    /** Whoever was logged in with the old password is out, on every device. */
    private void endAllSessions(UUID userId) {
        sessions.findByPrincipalName(userId.toString()).keySet().forEach(sessions::deleteById);
    }

}
