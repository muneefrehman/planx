package com.planx;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.hasSize;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.timeout;
import static org.mockito.Mockito.verify;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jayway.jsonpath.JsonPath;
import com.planx.notification.Emails;
import com.planx.organization.domain.Organization;
import com.planx.organization.repository.OrganizationRepository;
import com.planx.organization.domain.OrganizationStatus;
import com.planx.shared.security.MembershipRole;
import com.planx.shared.security.PlanxPrincipal;
import com.planx.user.UserStatus;
import com.planx.user.domain.User;
import com.planx.user.repository.UserRepository;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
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
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

/** The invitation API end to end. Only the e-mail is replaced, so the tests can read the token. */
@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
class InvitationApiTests {

    private static final String EMAIL = "eingeladen@example.com";
    private static final String PASSWORD = "lampe regen fahrrad";
    private static final PlanxPrincipal SUPER_ADMIN =
        new PlanxPrincipal(UUID.randomUUID(), "team@example.com", true, null, null);
    private static final AtomicInteger NEXT_IP = new AtomicInteger(1);

    @Autowired MockMvc mvc;
    @Autowired UserRepository users;
    @Autowired OrganizationRepository organizations;
    @Autowired PasswordEncoder passwordEncoder;
    @MockitoBean Emails emails;

    private UUID nord;
    private UUID sued;

    @BeforeEach
    void createOrganizations() {
        nord = organizations.save(new Organization("Test Nord")).getId();
        sued = organizations.save(new Organization("Test Süd")).getId();
    }

    @AfterEach
    void cleanUp() {
        users.findByEmailIgnoreCase(EMAIL).ifPresent(users::delete); // also deletes memberships and links
        organizations.deleteById(nord);
        organizations.deleteById(sued);
    }

    @Test
    void someoneNewAcceptsWithTheLinkAndLogsIn() throws Exception {
        invite(admin(nord), "COACH")
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.email").value(EMAIL))
            .andExpect(jsonPath("$.expired").value(false))
            .andExpect(jsonPath("$.accountExists").doesNotExist());
        String token = tokenFromEmail("Test Nord");

        link("check", "{\"token\":\"" + token + "\"}")
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.email").value(EMAIL))
            .andExpect(jsonPath("$.organizationNames[0]").value("Test Nord"));
        login().andExpect(status().isUnauthorized());

        acceptLink(token, "Passwort1234").andExpect(status().isBadRequest());
        acceptLink(token, PASSWORD).andExpect(status().isNoContent());

        login().andExpect(status().isOk())
            .andExpect(jsonPath("$.user.fullName").value("Erika Muster"))
            .andExpect(jsonPath("$.currentOrganization.name").value("Test Nord"))
            .andExpect(jsonPath("$.currentOrganization.role").value("COACH"));
        acceptLink(token, PASSWORD).andExpect(status().isGone()); // only once
    }

    @Test
    void oneLinkAcceptsTheInvitationsOfAllOrganizations() throws Exception {
        invite(admin(nord), "COACH");
        String oldToken = tokenFromEmail("Test Nord");
        invite(admin(sued), "STAFF");
        String newToken = tokenFromEmail("Test Süd");

        acceptLink(oldToken, PASSWORD).andExpect(status().isGone());
        acceptLink(newToken, PASSWORD).andExpect(status().isNoContent());

        login().andExpect(jsonPath("$.organizations", hasSize(2)));
    }

    @Test
    void someoneWithAnAccountButNoOrganizationCanLogInAndAccept() throws Exception {
        UUID userId = activeUser();
        login().andExpect(status().isForbidden());

        invite(admin(nord), "STAFF").andExpect(status().isCreated());
        verify(emails, timeout(5000))
            .sendInvitationToExistingUser(eq(EMAIL), eq("Erika Muster"), eq("Test Nord"), any());

        login().andExpect(status().isOk()).andExpect(jsonPath("$.organizations", hasSize(0)));
        PlanxPrincipal self = new PlanxPrincipal(userId, EMAIL, false, null, null);
        String list = mvc.perform(as(self, get("/api/auth/invitations")))
            .andExpect(jsonPath("$[0].organizationName").value("Test Nord"))
            .andReturn().getResponse().getContentAsString();
        String url = "/api/auth/invitations/" + JsonPath.read(list, "$[0].id") + "/accept";

        mvc.perform(as(admin(sued), post(url))).andExpect(status().isNotFound()); // someone else
        mvc.perform(as(self, post(url))).andExpect(status().isNoContent());
        mvc.perform(as(self, post(url))).andExpect(status().isNotFound());

        login().andExpect(jsonPath("$.currentOrganization.name").value("Test Nord"));
    }

    @Test
    void theSamePersonCannotBeInvitedTwiceButTheEmailCanBeSentAgain() throws Exception {
        String id = idOf(invite(admin(nord), "COACH"));
        String oldToken = tokenFromEmail("Test Nord");

        invite(admin(nord), "ADMIN")
            .andExpect(status().isConflict())
            .andExpect(jsonPath("$.title").value("Einladung nicht möglich"));

        mvc.perform(as(admin(nord), post("/api/invitations/" + id + "/resend"))).andExpect(status().isOk());
        verify(emails, timeout(5000).times(2)).sendInvitation(any(), any(), any(), any());
        acceptLink(oldToken, PASSWORD).andExpect(status().isGone());
    }

    @Test
    void twoOrganizationsCanInviteTheSamePersonAtTheSameMoment() throws Exception {
        CompletableFuture<Integer> first = CompletableFuture.supplyAsync(() -> inviteStatus(nord));
        CompletableFuture<Integer> second = CompletableFuture.supplyAsync(() -> inviteStatus(sued));

        assertThat(first.get()).isEqualTo(201);
        assertThat(second.get()).isEqualTo(201);
    }

    @Test
    void aWithdrawnInvitationCannotBeAccepted() throws Exception {
        String id = idOf(invite(admin(nord), "COACH"));
        String token = tokenFromEmail("Test Nord");

        mvc.perform(as(admin(nord), delete("/api/invitations/" + id))).andExpect(status().isNoContent());

        acceptLink(token, PASSWORD).andExpect(status().isGone());
        assertThat(users.findByEmailIgnoreCase(EMAIL)).isEmpty();
    }

    @Test
    void anAdminOnlySeesAndChangesTheirOwnOrganization() throws Exception {
        String id = idOf(invite(admin(nord), "COACH"));

        mvc.perform(as(admin(nord), get("/api/invitations"))).andExpect(jsonPath("$", hasSize(1)));
        mvc.perform(as(admin(sued), get("/api/invitations"))).andExpect(jsonPath("$", hasSize(0)));
        mvc.perform(as(admin(sued), post("/api/invitations/" + id + "/resend"))).andExpect(status().isNotFound());
        mvc.perform(as(admin(sued), delete("/api/invitations/" + id))).andExpect(status().isNotFound());
    }

    @Test
    void onlyAdminsCanInvite() throws Exception {
        for (MembershipRole role : new MembershipRole[] {MembershipRole.STAFF, MembershipRole.COACH}) {
            PlanxPrincipal principal = new PlanxPrincipal(UUID.randomUUID(), "x@example.com", false, nord, role);
            invite(principal, "COACH").andExpect(status().isForbidden());
            mvc.perform(as(principal, get("/api/invitations"))).andExpect(status().isForbidden());
        }
        mvc.perform(get("/api/invitations")).andExpect(status().isUnauthorized());
    }

    @Test
    void theSuperAdminInvitesTheFirstAdmin() throws Exception {
        String url = "/api/admin/organizations/" + nord + "/invitations";
        String body = "{\"email\":\"" + EMAIL + "\"}";

        mvc.perform(json(as(admin(nord), post(url)), body)).andExpect(status().isForbidden());
        mvc.perform(json(as(SUPER_ADMIN, post(url)), body))
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.role").value("ADMIN"));
    }

    @Test
    void theSuperAdminResendsAndWithdrawsAdminInvitations() throws Exception {
        String url = "/api/admin/organizations/" + nord + "/invitations";
        String id = idOf(mvc.perform(json(as(SUPER_ADMIN, post(url)), "{\"email\":\"" + EMAIL + "\"}")));

        mvc.perform(as(SUPER_ADMIN, get(url)))
            .andExpect(jsonPath("$", hasSize(1)))
            .andExpect(jsonPath("$[0].email").value(EMAIL));
        mvc.perform(as(SUPER_ADMIN, post(url + "/" + id + "/resend"))).andExpect(status().isOk());
        verify(emails, timeout(5000).times(2)).sendInvitation(eq(EMAIL), eq("Test Nord"), any(), any());

        mvc.perform(as(SUPER_ADMIN, delete(url + "/" + id))).andExpect(status().isNoContent());
        mvc.perform(as(SUPER_ADMIN, get(url))).andExpect(jsonPath("$", hasSize(0)));
        mvc.perform(as(admin(nord), get(url))).andExpect(status().isForbidden());
    }

    @Test
    void theSuperAdminHasNoAccessToOtherInvitations() throws Exception {
        String url = "/api/admin/organizations/" + nord + "/invitations";
        String id = idOf(invite(admin(nord), "COACH"));

        mvc.perform(as(SUPER_ADMIN, get(url))).andExpect(jsonPath("$", hasSize(0)));
        mvc.perform(as(SUPER_ADMIN, post(url + "/" + id + "/resend"))).andExpect(status().isNotFound());
        mvc.perform(as(SUPER_ADMIN, delete(url + "/" + id))).andExpect(status().isNotFound());
        mvc.perform(as(admin(nord), get("/api/invitations"))).andExpect(jsonPath("$", hasSize(1)));
    }

    @Test
    void nobodyIsInvitedToADeactivatedOrganization() throws Exception {
        Organization organization = organizations.findById(nord).orElseThrow();
        organization.setStatus(OrganizationStatus.SUSPENDED);
        organizations.save(organization);

        String url = "/api/admin/organizations/" + nord + "/invitations";
        mvc.perform(json(as(SUPER_ADMIN, post(url)), "{\"email\":\"" + EMAIL + "\"}"))
            .andExpect(status().isConflict())
            .andExpect(jsonPath("$.title").value("Organisation nicht aktiv"));
        assertThat(users.findByEmailIgnoreCase(EMAIL)).isEmpty();
    }

    @Test
    void invalidInputGetsGermanMessages() throws Exception {
        mvc.perform(json(as(admin(nord), post("/api/invitations")), "{\"email\":\"keine-adresse\"}"))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.email").value("Bitte geben Sie eine gültige E-Mail-Adresse ein."))
            .andExpect(jsonPath("$.errors.role").value("Bitte wählen Sie eine Rolle."));
    }

    private static PlanxPrincipal admin(UUID organizationId) {
        return new PlanxPrincipal(UUID.randomUUID(), "admin@example.com", false, organizationId, MembershipRole.ADMIN);
    }

    private UUID activeUser() {
        User user = new User(EMAIL, "Erika Muster");
        user.setStatus(UserStatus.ACTIVE);
        user.setPasswordHash(passwordEncoder.encode(PASSWORD));
        return users.save(user).getId();
    }

    private ResultActions invite(PlanxPrincipal principal, String role) throws Exception {
        String body = "{\"email\":\"" + EMAIL + "\",\"role\":\"" + role + "\"}";
        return mvc.perform(json(as(principal, post("/api/invitations")), body));
    }

    private int inviteStatus(UUID organizationId) {
        try {
            return invite(admin(organizationId), "COACH").andReturn().getResponse().getStatus();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private static String idOf(ResultActions result) throws Exception {
        return JsonPath.read(result.andReturn().getResponse().getContentAsString(), "$.id");
    }

    private String tokenFromEmail(String organizationName) {
        ArgumentCaptor<String> token = ArgumentCaptor.forClass(String.class);
        verify(emails, timeout(5000)).sendInvitation(eq(EMAIL), eq(organizationName), token.capture(), any());
        return token.getValue();
    }

    private ResultActions acceptLink(String token, String password) throws Exception {
        return link("accept", "{\"token\":\"" + token + "\",\"fullName\":\"Erika Muster\",\"password\":\""
            + password + "\"}");
    }

    private ResultActions link(String action, String body) throws Exception {
        return mvc.perform(json(post("/api/auth/invitation-link/" + action).with(csrf()), body));
    }

    private ResultActions login() throws Exception {
        String ip = "10.2.0." + NEXT_IP.getAndIncrement();
        String body = "{\"email\":\"" + EMAIL + "\",\"password\":\"" + PASSWORD + "\"}";
        return mvc.perform(json(post("/api/auth/login").with(csrf()), body).with(request -> {
            request.setRemoteAddr(ip);
            return request;
        }));
    }

    private static MockHttpServletRequestBuilder as(PlanxPrincipal principal, MockHttpServletRequestBuilder request) {
        return request.with(csrf()).with(authentication(
            UsernamePasswordAuthenticationToken.authenticated(principal, null, principal.authorities())));
    }

    private static MockHttpServletRequestBuilder json(MockHttpServletRequestBuilder request, String body) {
        return request.contentType(MediaType.APPLICATION_JSON).content(body);
    }
}
