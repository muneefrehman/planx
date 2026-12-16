package com.planx.user.repository;

import com.planx.user.domain.Membership;
import com.planx.user.domain.MembershipStatus;
import com.planx.user.domain.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.UUID;

public interface MembershipRepository extends JpaRepository<Membership, UUID> {

    List<Membership> findByUserId(UUID userId);

    List<Membership> findByOrganizationId(UUID organizationId);

    List<Membership> user(User user);

    List<Membership> findByUserIdAndStatus(UUID userId, MembershipStatus status);
}
