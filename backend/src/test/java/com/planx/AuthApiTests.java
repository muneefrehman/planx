package com.planx;

import static org.hamcrest.Matchers.nullValue;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.hamcrest.Matchers.allOf;
import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.hasItem;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;

import jakarta.servlet.http.Cookie;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

/**
 * The login API end to end: HTTP, CSRF, session cookie and the real database (Testcontainers).
 * Uses the local test users from db/local-data, so it runs with the "local" profile.
 */
@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("local")
@Import(TestcontainersConfiguration.class)
class AuthApiTests {

    private static final String PASSWORD = "PlanX-Lokal-2026!";
    private static final String SUED = "00000000-0000-0000-0000-00000000a002";
    private static final AtomicInteger NEXT_IP = new AtomicInteger(1);

    @Autowired MockMvc mvc;

    @Test
    void loginWithoutCsrfTokenIsRejected() throws Exception {
        mvc.perform(post("/api/auth/login").with(newIp()).contentType(MediaType.APPLICATION_JSON).content(login("admin@planx.test", PASSWORD)))
            .andExpect(status().isForbidden());
    }

    @Test
    void adminLogsStraightIntoTheirOrganization() throws Exception {
        mvc.perform(loginRequest("admin@planx.test", PASSWORD))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.user.email").value("admin@planx.test"))
            .andExpect(jsonPath("$.currentOrganization.name").value("Bildungsträger Nord (Test)"))
            .andExpect(jsonPath("$.currentOrganization.role").value("ADMIN"))
            .andExpect(jsonPath("$.organizationSelectionRequired").value(false))
            .andExpect(jsonPath("$..passwordHash").doesNotExist());
    }

    @Test
    void sessionCookieIsHttpOnlyAndSameSite() throws Exception {
        mvc.perform(loginRequest("admin@planx.test", PASSWORD))
            .andExpect(status().isOk())
            .andExpect(header().stringValues("Set-Cookie", hasItem(allOf(
                containsString("PLANX_SESSION="), containsString("HttpOnly"), containsString("SameSite=Lax")))));
    }

    @Test
    void sessionWorksUntilLogout() throws Exception {
        RequestPostProcessor session = sameSessionAs(mvc.perform(loginRequest("admin@planx.test", PASSWORD)).andReturn());

        mvc.perform(get("/api/auth/me").with(session))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.user.fullName").value("Anna Admin"));

        mvc.perform(post("/api/auth/logout").with(csrf()).with(session)).andExpect(status().isNoContent());

        mvc.perform(get("/api/auth/me").with(session)).andExpect(status().isUnauthorized());
    }

    @Test
    void coachWithTwoOrganizationsPicksOne() throws Exception {
        MvcResult login = mvc.perform(loginRequest("coach@planx.test", PASSWORD))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.organizationSelectionRequired").value(true))
            .andExpect(jsonPath("$.currentOrganization").value(nullValue()))
            .andExpect(jsonPath("$.organizations.length()").value(2))
            .andReturn();
        RequestPostProcessor session = sameSessionAs(login);

        mvc.perform(post("/api/auth/select-organization")
                .with(csrf())
                .with(session)
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"organizationId\":\"" + SUED + "\"}"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.currentOrganization.name").value("Bildungsträger Süd (Test)"))
            .andExpect(jsonPath("$.currentOrganization.role").value("STAFF"));
    }

    @Test
    void foreignOrganizationCannotBeSelected() throws Exception {
        RequestPostProcessor session = sameSessionAs(mvc.perform(loginRequest("admin@planx.test", PASSWORD)).andReturn());

        mvc.perform(post("/api/auth/select-organization")
                .with(csrf())
                .with(session)
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"organizationId\":\"" + SUED + "\"}"))
            .andExpect(status().isForbidden());
    }

    @Test
    void unknownEmailGetsAGermanError() throws Exception {
        mvc.perform(loginRequest("niemand@planx.test", "falsch"))
            .andExpect(status().isUnauthorized())
            .andExpect(jsonPath("$.title").value("Anmeldung fehlgeschlagen"))
            .andExpect(jsonPath("$.detail").value("E-Mail-Adresse oder Passwort ist falsch."));
    }

    @Test
    void emptyEmailGetsAFieldError() throws Exception {
        mvc.perform(loginRequest("", "x"))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.email").value("Bitte geben Sie Ihre E-Mail-Adresse ein."));
    }

    @Test
    void meWithoutLoginIsUnauthorized() throws Exception {
        mvc.perform(get("/api/auth/me")).andExpect(status().isUnauthorized());
    }

    private org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder loginRequest(
        String email, String password) {
        return post("/api/auth/login")
            .with(csrf())
            .with(newIp())
            .contentType(MediaType.APPLICATION_JSON)
            .content(login(email, password));
    }

    private static String login(String email, String password) {
        return "{\"email\":\"" + email + "\",\"password\":\"" + password + "\"}";
    }

    /** Every login gets its own IP, so the rate limit (10 per minute) never interferes between tests. */
    private static RequestPostProcessor newIp() {
        int n = NEXT_IP.getAndIncrement();
        return request -> {
            request.setRemoteAddr("10.0." + (n / 250) + "." + (n % 250 + 1));
            return request;
        };
    }

    /** Sends the next request with the PLANX_SESSION cookie from the given login. */
    private static RequestPostProcessor sameSessionAs(MvcResult login) {
        Cookie cookie = login.getResponse().getCookie("PLANX_SESSION");
        if (cookie == null) {
            throw new AssertionError(
                "No PLANX_SESSION cookie after login. Set-Cookie headers: " + login.getResponse().getHeaders("Set-Cookie"));
        }
        return request -> {
            request.setCookies(cookie);
            return request;
        };
    }
}
