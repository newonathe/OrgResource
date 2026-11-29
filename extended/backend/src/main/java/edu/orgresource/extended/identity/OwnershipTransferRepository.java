package edu.orgresource.extended.identity;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import jakarta.persistence.LockModeType;

public interface OwnershipTransferRepository extends JpaRepository<OwnershipTransfer, Long> {
    interface PendingMetadata {
        UUID getPublicId();
        UUID getFromPublicId();
        UUID getToPublicId();
        LocalDateTime getExpiresAt();
        long getVersion();
    }

    @Query("""
            select t.publicId as publicId, sender.publicId as fromPublicId, recipient.publicId as toPublicId,
                   t.expiresAt as expiresAt, t.version as version
            from OwnershipTransfer t
            join Membership sender on sender.id = t.fromMembershipId and sender.organizationId = t.organizationId
            join Membership recipient on recipient.id = t.toMembershipId and recipient.organizationId = t.organizationId
            join UserAccount senderAccount on senderAccount.id = sender.userId
            join UserAccount recipientAccount on recipientAccount.id = recipient.userId
            where t.organizationId = :org and t.status = 'PENDING' and t.expiresAt > :now
              and sender.status = 'ACTIVE' and sender.role = 'OWNER' and senderAccount.status = 'ACTIVE'
              and (sender.id = :actor or (recipient.id = :actor
                and recipient.status = 'ACTIVE' and recipient.role = 'ADMIN' and recipientAccount.status = 'ACTIVE'))
            """)
    Optional<PendingMetadata> findEligiblePendingMetadata(@Param("org") long orgId,
            @Param("actor") long membershipId, @Param("now") LocalDateTime now);

    Optional<OwnershipTransfer> findByOrganizationIdAndPublicId(Long organizationId, java.util.UUID publicId);
    boolean existsByOrganizationIdAndStatus(Long organizationId, OwnershipTransfer.Status status);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select t from OwnershipTransfer t where t.organizationId = :org and t.status = 'PENDING' order by t.id")
    List<OwnershipTransfer> lockPendingByOrganization(@Param("org") Long orgId);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select t from OwnershipTransfer t where t.organizationId = :org and t.publicId = :id")
    Optional<OwnershipTransfer> lockByOrgAndPublicId(@Param("org") Long orgId, @Param("id") java.util.UUID id);
    List<OwnershipTransfer> findTop100ByStatusAndExpiresAtLessThanEqualOrderByOrganizationIdAscIdAsc(
            OwnershipTransfer.Status status, java.time.LocalDateTime expiresAt);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select t from OwnershipTransfer t where t.id = :id")
    Optional<OwnershipTransfer> lockById(@Param("id") Long id);
}
