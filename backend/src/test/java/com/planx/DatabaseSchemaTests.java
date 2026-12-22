package com.planx;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.planx.organization.domain.Organization;
import com.planx.organization.repository.OrganizationRepository;
import com.planx.subscription.domain.Plan;
import com.planx.subscription.domain.Subscription;
import com.planx.subscription.repository.PlanRepository;
import com.planx.subscription.repository.SubscriptionRepository;
import com.planx.user.domain.Membership;
import com.planx.shared.security.MembershipRole;
import com.planx.user.domain.User;
import com.planx.user.repository.MembershipRepository;
import com.planx.user.repository.UserRepository;
import jakarta.transaction.Transactional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataIntegrityViolationException;

/** Checks the most important database rules against a real Postgres (Testcontainers). */
@SpringBootTest
@Import(TestcontainersConfiguration.class)
@Transactional // every test is rolled back afterward
public class DatabaseSchemaTests {

    @Autowired
    OrganizationRepository organizations;
    @Autowired
    UserRepository users;
    @Autowired
    MembershipRepository memberships;
    @Autowired
    PlanRepository plans;
    @Autowired
    SubscriptionRepository subscriptions;

    @Test
    void userCanBelongToSeveralOrganizationsWithDifferentRoles() {
        Organization a = organizations.save(new Organization("Bildungsträger A"));
        Organization b = organizations.save(new Organization("Bildungsträger B"));
        User user = users.save(new User("coach@example.com", "Max Muster"));

        memberships.saveAndFlush(new Membership(a.getId(), user, MembershipRole.COACH));
        memberships.saveAndFlush(new Membership(b.getId(), user, MembershipRole.ADMIN));

        assertThat(memberships.findByUserId(user.getId()))
            .extracting(Membership::getRole)
            .containsExactlyInAnyOrder(MembershipRole.COACH, MembershipRole.ADMIN);
    }

    @Test
    void userCannotJoinTheSameOrganizationTwice() {
        Organization org = organizations.save(new Organization("Bildungsträger A"));
        User user = users.save(new User("staff@example.com", "Erika Muster"));
        memberships.saveAndFlush(new Membership(org.getId(), user, MembershipRole.STAFF));

        assertThatThrownBy(
            () -> memberships.saveAndFlush(new Membership(org.getId(), user, MembershipRole.ADMIN))
        ).isInstanceOf(DataIntegrityViolationException.class);
    }

    @Test
    void emailIsUniqueRegardlessOfCase() {
        users.saveAndFlush(new User("Max@Example.com", "Max Muster"));
        assertThat(users.findByEmailIgnoreCase("MAX@EXAMPLE.COM")).isPresent();
        assertThatThrownBy(
            () -> users.saveAndFlush(new User("max@example.com", "Someone Else"))
        ).isInstanceOf(DataIntegrityViolationException.class);
    }

    @Test
    void organizationCanHaveOnlyOneCurrentSubscription() {
        Organization org = organizations.save(new Organization("Bildungsträger A"));
        Plan starter = plans.findByCode("STARTER").orElseThrow();
        subscriptions.saveAndFlush(new Subscription(org.getId(), starter));

        assertThatThrownBy(
            () -> subscriptions.saveAndFlush(new Subscription(org.getId(), starter))
        ).isInstanceOf(DataIntegrityViolationException.class);
    }

}
