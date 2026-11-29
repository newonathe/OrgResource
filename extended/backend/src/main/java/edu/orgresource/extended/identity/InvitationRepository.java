package edu.orgresource.extended.identity;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import jakarta.persistence.LockModeType;

public interface InvitationRepository extends JpaRepository<Invitation, Long> {
    interface Metadata {
        Long getId();
        UUID getPublicId();
        Membership.Role getRole();
        Invitation.Status getStatus();
        LocalDateTime getExpiresAt();
        long getVersion();
    }

    String METADATA_FIELDS = "select i.id as id, i.publicId as publicId, i.role as role, "
            + "i.status as status, i.expiresAt as expiresAt, i.version as version "
            + "from Invitation i where i.organizationId = :org and i.role in :roles";

    @Query(METADATA_FIELDS + " and i.publicId = :cursor")
    Optional<Metadata> findMetadataCursor(@Param("org") long orgId, @Param("cursor") UUID cursor,
            @Param("roles") List<Membership.Role> roles);

    @Query(METADATA_FIELDS + " " + """
            and i.id > :after and (
                :status is null
                or (i.status = :status and (i.status <> 'INVITED' or i.expiresAt > :now))
                or (:includeElapsed = true and i.status = 'INVITED' and i.expiresAt <= :now))
            order by i.id
            """)
    List<Metadata> findMetadataPage(@Param("org") long orgId, @Param("after") long afterId,
            @Param("roles") List<Membership.Role> roles, @Param("status") Invitation.Status status,
            @Param("now") LocalDateTime now, @Param("includeElapsed") boolean includeElapsed, Pageable page);

    interface LockTarget {
        Long getId();
        Long getOrganizationId();
    }
    java.util.Optional<Invitation> findByOrganizationIdAndPublicId(Long organizationId, java.util.UUID publicId);
    java.util.Optional<Invitation> findByTokenHash(byte[] hash);
    @Query("select i.id as id, i.organizationId as organizationId from Invitation i where i.tokenHash = :hash")
    Optional<LockTarget> findLockTargetByTokenHash(@Param("hash") byte[] hash);
    java.util.List<Invitation> findTop100ByStatusAndExpiresAtLessThanEqualOrderByOrganizationIdAscIdAsc(
            Invitation.Status status, java.time.LocalDateTime expiresAt);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select i from Invitation i where i.id = :id")
    Optional<Invitation> lockById(@Param("id") Long id);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select i from Invitation i where i.tokenHash = :hash")
    Optional<Invitation> lockByTokenHash(@Param("hash") byte[] hash);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select i from Invitation i where i.organizationId = :org and i.publicId = :id")
    Optional<Invitation> lockByOrgAndPublicId(@Param("org") Long orgId, @Param("id") java.util.UUID id);
}
