package com.planx.auth.repository;

import com.planx.auth.domain.OneTimeToken;
import com.planx.auth.domain.TokenPurpose;
import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

import java.util.Optional;
import java.util.UUID;

public interface OneTimeTokenRepository extends JpaRepository<OneTimeToken, UUID> {

    Optional<OneTimeToken> findByTokenHash(String tokenHash);

    /** Locks the row until the transaction ends, so two requests can't use the same link at once. */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    Optional<OneTimeToken> findWithLockByTokenHash(String tokenHash);

    @Modifying
    @Query("delete from OneTimeToken t where t.userId = :userId and t.purpose = :purpose")
    void deleteAllOf(UUID userId, TokenPurpose purpose);

}
