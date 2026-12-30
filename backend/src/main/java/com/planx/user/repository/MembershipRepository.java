package com.planx.user.repository;

import com.planx.user.domain.Membership;
import com.planx.user.domain.MembershipStatus;
import com.planx.user.domain.User;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

import java.util.Collection;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface MembershipRepository extends JpaRepository<Membership, UUID> {

    List<Membership> findByUserId(UUID userId);

    List<Membership> findByOrganizationId(UUID organizationId);

    List<Membership> user(User user);

    List<Membership> findByUserIdAndStatus(UUID userId, MembershipStatus status);

    Optional<Membership> findByOrganizationIdAndUserId(UUID organizationId, UUID userId);

    Optional<Membership> findByIdAndOrganizationIdAndStatus(UUID id, UUID organizationId, MembershipStatus status);

    @EntityGraph(attributePaths = "user") // loads the users in the same query
    List<Membership> findByOrganizationIdAndStatusOrderByCreatedAtDesc(UUID organizationId, MembershipStatus status);

    /** Deletes only if it is still an invitation. Returns the number of deleted rows (0 or 1). */
    @Modifying
    @Query("""
            delete from Membership m
            where m.id = :id and m.organizationId = :organizationId
              and m.status = com.planx.user.domain.MembershipStatus.INVITED""")
    int deleteInvitation(UUID id, UUID organizationId);

    @Query("""
            select m.user.id from Membership m
            where m.organizationId = :organizationId
              and m.status = com.planx.user.domain.MembershipStatus.ACTIVE""")
    List<UUID> findActiveUserIds(UUID organizationId);

    @Query("""
            select m.organizationId as organizationId, count(m) as members from Membership m
            where m.organizationId in :organizationIds
              and m.status = com.planx.user.domain.MembershipStatus.ACTIVE
            group by m.organizationId""")
    List<MemberCount> countActive(Collection<UUID> organizationIds);

    interface MemberCount {
        UUID getOrganizationId();

        long getMembers();
    }
}
