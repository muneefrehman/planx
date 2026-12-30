package com.planx;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jayway.jsonpath.JsonPath;
import com.planx.organization.repository.OrganizationRepository;
import com.planx.shared.security.MembershipRole;
import com.planx.shared.security.PlanxPrincipal;
import com.planx.subscription.domain.Subscription;
import com.planx.subscription.domain.SubscriptionStatus;
import com.planx.subscription.repository.SubscriptionRepository;
import com.planx.user.UserStatus;
import com.planx.user.domain.Membership;
import com.planx.user.domain.User;
import com.planx.user.repository.MembershipRepository;
import com.planx.user.repository.UserRepository;
import jakarta.servlet.http.Cookie;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

/** The Super Admin's organization API end to end, against a real Postgres. */
@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
class OrganizationManagementApiTests {

    private static final String URL = "/api/admin/organizations";
    private static final String EMAIL = "mitglied@example.com";
    private static final String PASSWORD = "lampe regen fahrrad";
    private static final PlanxPrincipal SUPER_ADMIN =
        new PlanxPrincipal(UUID.randomUUID(), "team@example.com", true, null, null);

    @Autowired MockMvc mvc;
    @Autowired OrganizationRepository organizations;
    @Autowired SubscriptionRepository subscriptions;
    @Autowired UserRepository users;
    @Autowired MembershipRepository memberships;
    @Autowired PasswordEncoder passwordEncoder;

    private final List<UUID> created = new ArrayList<>();

    @AfterEach
    void cleanUp() {
        users.findByEmailIgnoreCase(EMAIL).ifPresent(users::delete); // also deletes the memberships
        for (UUID id : created) {
            subscriptions.deleteAll(subscriptions.findByOrganizationId(id));
            organizations.deleteById(id);
        }
    }

    @Test
    void aNewOrganizationHasItsPlanAndNoUsers() throws Exception {
        UUID id = create(" Akademie Test ", "STARTER");

        String entry = "$[?(@.id == '" + id + "')]";
        mvc.perform(as(SUPER_ADMIN, get(URL)))
            .andExpect(status().isOk())
            .andExpect(jsonPath(entry + ".name").value("Akademie Test"))
            .andExpect(jsonPath(entry + ".active").value(true))
            .andExpect(jsonPath(entry + ".plan.code").value("STARTER"))
            .andExpect(jsonPath(entry + ".userCount").value(0));
    }

    @Test
    void aNameCanOnlyBeUsedOnce() throws Exception {
        UUID first = create("Akademie Test", "STARTER");
        UUID second = create("Akademie Zwei", "STARTER");

        send(post(URL), "akademie test", "STARTER")
            .andExpect(status().isConflict())
            .andExpect(jsonPath("$.errors.name").value("Es gibt bereits eine Organisation mit diesem Namen."));
        send(put(URL + "/" + second), "Akademie Test", "STARTER").andExpect(status().isConflict());
        send(put(URL + "/" + first), "AKADEMIE Test", "STARTER").andExpect(status().isOk()); // its own name
    }

    @Test
    void changingThePlanKeepsTheOldOneAsHistory() throws Exception {
        UUID id = create("Akademie Test", "STARTER");

        send(put(URL + "/" + id), "Akademie Neu", "PROFESSIONAL")
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.name").value("Akademie Neu"))
            .andExpect(jsonPath("$.plan.code").value("PROFESSIONAL"));
        send(put(URL + "/" + id), "Akademie Neu", "PROFESSIONAL").andExpect(status().isOk()); // nothing new

        assertThat(subscriptions.findByOrganizationId(id))
            .extracting(Subscription::getStatus)
            .containsExactlyInAnyOrder(SubscriptionStatus.CANCELLED, SubscriptionStatus.ACTIVE);
    }

    @Test
    void anUnknownPlanCreatesNothing() throws Exception {
        long before = organizations.count();

        send(post(URL), "Akademie Test", "GOLD")
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.planCode").value("Diesen Tarif gibt es nicht."));

        assertThat(organizations.count()).isEqualTo(before);
    }

    @Test
    void deactivatingEndsTheAccessOfItsUsersImmediately() throws Exception {
        UUID id = create("Akademie Test", "STARTER");
        addMember(id);
        Cookie session = login().andExpect(status().isOk()).andReturn().getResponse().getCookie("PLANX_SESSION");
        mvc.perform(get("/api/auth/me").cookie(session)).andExpect(status().isOk());

        mvc.perform(as(SUPER_ADMIN, post(URL + "/" + id + "/deactivate")))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.active").value(false))
            .andExpect(jsonPath("$.userCount").value(1)); // nothing is deleted

        mvc.perform(get("/api/auth/me").cookie(session)).andExpect(status().isUnauthorized());
        login().andExpect(status().isForbidden());

        mvc.perform(as(SUPER_ADMIN, post(URL + "/" + id + "/activate"))).andExpect(jsonPath("$.active").value(true));
        login().andExpect(status().isOk());
    }

    @Test
    void onlySuperAdminsHaveAccess() throws Exception {
        PlanxPrincipal admin =
            new PlanxPrincipal(UUID.randomUUID(), "x@example.com", false, UUID.randomUUID(), MembershipRole.ADMIN);

        mvc.perform(as(admin, get(URL))).andExpect(status().isForbidden());
        mvc.perform(as(admin, get("/api/admin/plans"))).andExpect(status().isForbidden());
        mvc.perform(as(admin, post(URL + "/" + UUID.randomUUID() + "/deactivate"))).andExpect(status().isForbidden());
        mvc.perform(get(URL)).andExpect(status().isUnauthorized());
    }

    @Test
    void plansAreSortedBySize() throws Exception {
        mvc.perform(as(SUPER_ADMIN, get("/api/admin/plans")))
            .andExpect(jsonPath("$[0].code").value("STARTER"))
            .andExpect(jsonPath("$[1].code").value("PROFESSIONAL"))
            .andExpect(jsonPath("$[2].code").value("ENTERPRISE"));
    }

    @Test
    void invalidRequestsGetGermanMessages() throws Exception {
        mvc.perform(as(SUPER_ADMIN, post(URL)).contentType(MediaType.APPLICATION_JSON).content("{}"))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.name").value("Bitte geben Sie einen Namen ein."))
            .andExpect(jsonPath("$.errors.planCode").value("Bitte wählen Sie einen Tarif."));
        mvc.perform(as(SUPER_ADMIN, post(URL + "/" + UUID.randomUUID() + "/deactivate")))
            .andExpect(status().isNotFound());
    }

    private UUID create(String name, String planCode) throws Exception {
        String body = send(post(URL), name, planCode)
            .andExpect(status().isCreated())
            .andReturn()
            .getResponse()
            .getContentAsString();
        UUID id = UUID.fromString(JsonPath.read(body, "$.id"));
        created.add(id);
        return id;
    }

    private ResultActions send(MockHttpServletRequestBuilder request, String name, String planCode) throws Exception {
        return mvc.perform(as(SUPER_ADMIN, request)
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"name\":\"" + name + "\",\"planCode\":\"" + planCode + "\"}"));
    }

    private void addMember(UUID organizationId) {
        User user = new User(EMAIL, "Erika Muster");
        user.setStatus(UserStatus.ACTIVE);
        user.setPasswordHash(passwordEncoder.encode(PASSWORD));
        memberships.save(new Membership(organizationId, users.save(user), MembershipRole.COACH));
    }

    private ResultActions login() throws Exception {
        return mvc.perform(post("/api/auth/login")
            .with(csrf())
            .with(request -> {
                request.setRemoteAddr("10.3.0.1");
                return request;
            })
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"email\":\"" + EMAIL + "\",\"password\":\"" + PASSWORD + "\"}"));
    }

    private static MockHttpServletRequestBuilder as(PlanxPrincipal principal, MockHttpServletRequestBuilder request) {
        return request.with(csrf()).with(authentication(
            UsernamePasswordAuthenticationToken.authenticated(principal, null, principal.authorities())));
    }
}
