package com.planx;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.after;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.timeout;
import static org.mockito.Mockito.verify;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.planx.notification.Emails;
import com.planx.user.UserStatus;
import com.planx.user.domain.User;
import com.planx.user.repository.UserRepository;
import jakarta.servlet.http.Cookie;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;

/** The password reset API end to end. Only the e-mail is replaced, so the tests can read the token. */
@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
class PasswordResetApiTests {

    private static final String OLD_PASSWORD = "altes passwort lampe";
    private static final String NEW_PASSWORD = "neues passwort regen";
    private static final AtomicInteger NEXT_IP = new AtomicInteger(1);

    @Autowired MockMvc mvc;
    @Autowired UserRepository users;
    @Autowired PasswordEncoder passwordEncoder;
    @MockitoBean Emails emails;

    private User user;

    @BeforeEach
    void createUser() {
        // A new address for every test, because only 3 e-mails per address are allowed in 15 minutes
        user = new User("reset-" + UUID.randomUUID() + "@example.com", "Erika Muster");
        user.setStatus(UserStatus.ACTIVE);
        user.setSuperAdmin(true); // can log in without an organization
        user.setPasswordHash(passwordEncoder.encode(OLD_PASSWORD));
        user = users.save(user);
    }

    @AfterEach
    void deleteUser() {
        users.deleteById(user.getId());
    }

    @Test
    void theNewPasswordReplacesTheOldOneAndEndsAllSessions() throws Exception {
        Cookie session = login(OLD_PASSWORD).andReturn().getResponse().getCookie("PLANX_SESSION");
        mvc.perform(get("/api/auth/me").cookie(session)).andExpect(status().isOk());

        requestLink(user.getEmail()).andExpect(status().isAccepted());
        String token = tokenFromEmail();
        check(token).andExpect(status().isNoContent());
        confirm(token, NEW_PASSWORD).andExpect(status().isNoContent());

        mvc.perform(get("/api/auth/me").cookie(session)).andExpect(status().isUnauthorized());
        login(OLD_PASSWORD).andExpect(status().isUnauthorized());
        login(NEW_PASSWORD).andExpect(status().isOk());
    }

    @Test
    void aLinkWorksOnlyOnce() throws Exception {
        requestLink(user.getEmail());
        String token = tokenFromEmail();
        confirm(token, NEW_PASSWORD).andExpect(status().isNoContent());

        check(token).andExpect(status().isGone());
        confirm(token, "noch ein anderes passwort")
            .andExpect(status().isGone())
            .andExpect(jsonPath("$.title").value("Link ungültig"));
        login(NEW_PASSWORD).andExpect(status().isOk());
    }

    @Test
    void aWeakPasswordIsRejectedAndTheLinkStaysValid() throws Exception {
        requestLink(user.getEmail());
        String token = tokenFromEmail();

        confirm(token, "Passwort1234")
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.password").value(
                "Dieses Passwort ist zu leicht zu erraten. Bitte wählen Sie ein anderes."));

        confirm(token, NEW_PASSWORD).andExpect(status().isNoContent());
    }

    @Test
    void anUnknownAddressGetsTheSameAnswerButNoEmail() throws Exception {
        requestLink("niemand@example.com").andExpect(status().isAccepted());

        verifyNoEmailIsSent();
    }

    @Test
    void aDisabledUserGetsNoEmail() throws Exception {
        user.setStatus(UserStatus.DISABLED);
        user = users.save(user);

        requestLink(user.getEmail()).andExpect(status().isAccepted());

        verifyNoEmailIsSent();
    }

    @Test
    void aUserDisabledAfterTheRequestCannotUseTheLink() throws Exception {
        requestLink(user.getEmail());
        String token = tokenFromEmail();
        user.setStatus(UserStatus.DISABLED);
        user = users.save(user);

        confirm(token, NEW_PASSWORD).andExpect(status().isGone());
    }

    @Test
    void aResetEndsTheLoginLock() throws Exception {
        for (int i = 0; i < 5; i++) {
            login("falsches passwort");
        }
        login(OLD_PASSWORD).andExpect(status().isLocked());

        requestLink(user.getEmail());
        confirm(tokenFromEmail(), NEW_PASSWORD).andExpect(status().isNoContent());

        login(NEW_PASSWORD).andExpect(status().isOk());
    }

    @Test
    void anAddressGetsAtMostThreeEmails() throws Exception {
        for (int i = 0; i < 5; i++) {
            requestLink(user.getEmail()).andExpect(status().isAccepted());
        }

        verify(emails, after(1000).times(3)).sendPasswordReset(eq(user.getEmail()), any(), any(), any());
    }

    @Test
    void oneIpAddressCanOnlySendTenRequests() throws Exception {
        for (int i = 0; i < 10; i++) {
            requestLink("niemand" + i + "@example.com", "10.9.9.9").andExpect(status().isAccepted());
        }

        requestLink("niemand@example.com", "10.9.9.9").andExpect(status().isTooManyRequests());
    }

    @Test
    void withoutCsrfTokenTheRequestIsRejected() throws Exception {
        mvc.perform(post("/api/auth/password-reset/request")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"email\":\"niemand@example.com\"}"))
            .andExpect(status().isForbidden());
    }

    private String tokenFromEmail() {
        ArgumentCaptor<String> token = ArgumentCaptor.forClass(String.class);
        verify(emails, timeout(5000)).sendPasswordReset(eq(user.getEmail()), eq("Erika Muster"), token.capture(), any());
        return token.getValue();
    }

    private void verifyNoEmailIsSent() {
        verify(emails, after(500).never()).sendPasswordReset(any(), any(), any(), any());
    }

    private ResultActions requestLink(String email) throws Exception {
        return requestLink(email, "10.1.0." + NEXT_IP.getAndIncrement());
    }

    private ResultActions requestLink(String email, String ip) throws Exception {
        return send("/api/auth/password-reset/request", "{\"email\":\"" + email + "\"}", ip);
    }

    private ResultActions check(String token) throws Exception {
        return send("/api/auth/password-reset/check", "{\"token\":\"" + token + "\"}", "10.1.1.1");
    }

    private ResultActions confirm(String token, String password) throws Exception {
        String body = "{\"token\":\"" + token + "\",\"password\":\"" + password + "\"}";
        return send("/api/auth/password-reset/confirm", body, "10.1.1.1");
    }

    private ResultActions login(String password) throws Exception {
        String body = "{\"email\":\"" + user.getEmail() + "\",\"password\":\"" + password + "\"}";
        return send("/api/auth/login", body, "10.1.2." + NEXT_IP.getAndIncrement());
    }

    private ResultActions send(String url, String body, String ip) throws Exception {
        return mvc.perform(post(url)
            .with(csrf())
            .with(request -> {
                request.setRemoteAddr(ip);
                return request;
            })
            .contentType(MediaType.APPLICATION_JSON)
            .content(body));
    }
}
