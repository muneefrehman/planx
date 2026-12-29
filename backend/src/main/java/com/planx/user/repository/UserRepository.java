package com.planx.user.repository;

import com.planx.user.domain.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

import java.util.Optional;
import java.util.UUID;

public interface UserRepository extends JpaRepository<User, UUID> {

    Optional<User> findByEmailIgnoreCase(String email);

    /** Deletes a user who never accepted an invitation and has no other one left. */
    @Modifying
    @Query("""
            delete from User u
            where u.id = :id and u.status = com.planx.user.UserStatus.INVITED
              and not exists (select 1 from Membership m where m.user.id = u.id)""")
    void deleteIfOnlyInvited(UUID id);

}
