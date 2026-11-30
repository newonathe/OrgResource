package edu.orgresource.extended.service;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;

import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.api.InventoryDtos;
import edu.orgresource.extended.domain.Allocation;
import edu.orgresource.extended.domain.AllocationStatus;
import edu.orgresource.extended.domain.ResourceType;
import edu.orgresource.extended.identity.C1AuditService;
import edu.orgresource.extended.repository.AllocationRepository;
import edu.orgresource.extended.service.InventoryService.Actor;
import edu.orgresource.extended.service.InventoryService.AllocationSnapshot;
import edu.orgresource.extended.service.InventoryService.LockedAllocation;
import edu.orgresource.extended.service.InventoryService.OperationResponse;

@Service
@Transactional(isolation = Isolation.READ_COMMITTED)
public class CpxSettlementService {
    private static final String ROUTE = "CPX:allocation-settlement";
    private final CpxCatalogPolicy policy;
    private final InventoryService inventory;
    private final AllocationRepository allocations;
    private final edu.orgresource.extended.repository.ResourceRepository resources;
    private final JdbcTemplate jdbc;
    private final C1AuditService audit;
    private final Clock clock;

    public CpxSettlementService(CpxCatalogPolicy policy, InventoryService inventory, AllocationRepository allocations,
            edu.orgresource.extended.repository.ResourceRepository resources, JdbcTemplate jdbc, C1AuditService audit, @Qualifier("businessClock") Clock clock) {
        this.policy = policy;
        this.inventory = inventory;
        this.allocations = allocations;
        this.resources = resources;
        this.jdbc = jdbc;
        this.audit = audit;
        this.clock = clock;
    }

    public Summary summary(UUID orgId, UUID allocationId) {
        Actor actor = actor(orgId, false);
        var locked = lock(actor, allocationId);
        requireReusable(locked);
        var allocation = locked.allocation();
        Counts counts = counts(allocation);
        return new Summary(allocationId, counts.issued(), counts.outstanding(), counts.returned(),
                counts.damaged(), counts.lost(), allocation.status.name(), allocation.version);
    }

    public OperationResponse settle(UUID orgId, UUID allocationId, Request body, String key, String version, String requestId) {
        Actor actor = actor(orgId, true);
        var locked = lock(actor, allocationId);
        requireReusable(locked);
        if (body == null || body.kind() == null || body.quantity() == null || body.quantity() < 1
                || body.quantity() > 1000000)
            throw new C1ApiException(400, "VALIDATION_FAILED", "Choose a settlement kind and a positive quantity.");
        UUID operation = CpxCatalogService.requireOperation(body.operationId());
        InventoryService.validateIdempotencyKey(key);
        long org = actor.organization().id;
        byte[] hash = InventoryService.fingerprint(ROUTE + "|" + orgId + "|" + allocationId + "|" + inventory.toJson(body));
        var previous = inventory.findMovementByOperation(org, operation);
        if (previous.isPresent()) {
            var movement = previous.get();
            if (movement.actorUserId() != actor.userId() || !Arrays.equals(movement.requestFingerprint(), hash))
                throw new C1ApiException(409, "OPERATION_ID_REUSED", "The operation identity is already committed.");
            return inventory.replaySettlement(actor, ROUTE, key, movement, requestId);
        }
        var claim = inventory.accessClaim(actor, ROUTE, key, hash, operation);
        if (claim.replay() != null) return claim.replay();
        Allocation allocation = locked.allocation();
        InventoryService.requireVersion(version, allocation.version);
        Counts before = counts(allocation);
        if (allocation.status != AllocationStatus.ISSUED || body.quantity() > before.outstanding())
            throw new C1ApiException(409, "SETTLEMENT_EXCEEDS_CUSTODY", "Settle only the quantity still in issued custody.");
        LocalDateTime now = LocalDateTime.now(clock);
        inventory.availableQuantity(locked.resource(), now);
        int quantity = body.quantity();
        int lost = body.kind() == Kind.RETURN_USABLE ? 0 : quantity;
        int outstanding = before.outstanding() - quantity;
        AllocationStatus after = outstanding > 0 ? AllocationStatus.ISSUED
                : before.lost() + before.damaged() + lost == 0 ? AllocationStatus.RETURNED : AllocationStatus.SETTLED_WITH_LOSS;
        var resource = locked.resource();
        if (lost > 0) {
            if (resource.totalQuantity < lost) throw integrity();
            resource.totalQuantity -= lost;
        }
        LocalDateTime eventTime = audit.now();
        inventory.insertMovement(resource, allocation, actor.membership().id, operation, hash, body.kind().name(),
                quantity, -lost, -quantity, eventTime);
        if (jdbc.update("UPDATE allocation SET status=?,returned_at=?,version=version+1 WHERE organization_id=? AND id=? AND version=?",
                after.name(), after == AllocationStatus.RETURNED ? Timestamp.valueOf(now) : null, org, allocation.id, allocation.version) != 1)
            throw integrity();
        // Flush the managed resource total before checking the ledger and custody again.
        if (lost > 0) resources.saveAndFlush(resource);
        inventory.availableQuantity(resource, now);
        audit.appendAt(org, actor.userId(), "ALLOCATION_SETTLED", "allocation", allocationId.toString(), eventTime);
        return inventory.complete(claim, requestId, 200,
                new InventoryDtos.MovementReceipt(operation, resource.publicId, allocationId, body.kind().name(),
                        quantity, -lost, -quantity, eventTime.toString()), InventoryService.etag(allocation.version + 1));
    }

    private Actor actor(UUID org, boolean mutation) {
        policy.requireEnabled();
        Actor actor = inventory.lockPathOrganization(org, mutation);
        InventoryService.requireStockRole(actor.membership());
        return actor;
    }

    private LockedAllocation lock(Actor actor, UUID id) {
        long org = actor.organization().id;
        var row = allocations.findOperationSnapshotByPublicId(id, org)
                .orElseThrow(() -> new C1ApiException(404, "NOT_FOUND", "The requested allocation was not found."));
        return inventory.lockAllocation(new AllocationSnapshot(row.getAllocationId(), row.getProjectId(),
                row.getResourceId(), row.getRequirementId(), row.getRequirementQuantity()), org);
    }

    private static void requireReusable(LockedAllocation locked) {
        if (locked.resource().type != ResourceType.REUSABLE)
            throw new C1ApiException(409, "RESOURCE_TYPE_MISMATCH", "Only reusable custody can be settled.");
    }

    private Counts counts(Allocation allocation) {
        Counts totals = jdbc.queryForObject("""
                SELECT COALESCE(SUM(CASE WHEN kind='ISSUE' THEN quantity ELSE 0 END),0),
                       COALESCE(SUM(CASE WHEN kind IN ('RETURN','RETURN_USABLE') THEN quantity ELSE 0 END),0),
                       COALESCE(SUM(CASE WHEN kind='WRITE_OFF_DAMAGED' THEN quantity ELSE 0 END),0),
                       COALESCE(SUM(CASE WHEN kind='WRITE_OFF_LOST' THEN quantity ELSE 0 END),0)
                  FROM stock_movement WHERE organization_id=? AND allocation_id=? AND resource_id=?
                """, (rs, row) -> new Counts(rs.getInt(1), rs.getInt(2), rs.getInt(3), rs.getInt(4)),
                allocation.organizationId, allocation.id, allocation.resourceId);
        if (totals == null || (totals.issued() != 0 && totals.issued() != allocation.quantity)
                || totals.outstanding() < 0 || (allocation.status == AllocationStatus.ISSUED && totals.outstanding() <= 0)
                || (allocation.status != AllocationStatus.ISSUED && totals.outstanding() != 0)
                || (allocation.status == AllocationStatus.SETTLED_WITH_LOSS && totals.damaged() + totals.lost() == 0))
            throw integrity();
        return totals;
    }

    private static C1ApiException integrity() {
        return new C1ApiException(500, "INVENTORY_INTEGRITY_FAILURE", "Custody could not be reconciled.");
    }

    private record Counts(int issued, int returned, int damaged, int lost) {
        int outstanding() { return issued - returned - damaged - lost; }
    }
    public enum Kind { RETURN_USABLE, WRITE_OFF_DAMAGED, WRITE_OFF_LOST }
    public record Request(UUID operationId, Kind kind, Integer quantity) { }
    public record Summary(UUID allocationId, int issuedQuantity, int outstandingQuantity, int usableReturnedQuantity,
                          int damagedWrittenOffQuantity, int lostWrittenOffQuantity, String status, long version) { }
}
