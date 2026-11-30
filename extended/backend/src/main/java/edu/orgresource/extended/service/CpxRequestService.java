package edu.orgresource.extended.service;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;

import edu.orgresource.extended.api.ApiDtos.WorkspacePage;
import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.domain.AllocationStatus;
import edu.orgresource.extended.domain.Project;
import edu.orgresource.extended.identity.C1AuditService;
import edu.orgresource.extended.identity.Membership;
import edu.orgresource.extended.identity.MembershipRepository;
import edu.orgresource.extended.identity.UserAccount;
import edu.orgresource.extended.identity.UserAccountRepository;
import edu.orgresource.extended.repository.AllocationRepository;
import edu.orgresource.extended.repository.ProjectRepository;
import edu.orgresource.extended.repository.ResourceRequirementRepository;
import edu.orgresource.extended.service.InventoryService.Actor;
import edu.orgresource.extended.service.InventoryService.AllocationSnapshot;
import edu.orgresource.extended.service.InventoryService.OperationResponse;

@Service
@Transactional(isolation = Isolation.READ_COMMITTED)
public class CpxRequestService {
    private static final String ELIGIBLE_PROJECT = """
            FROM project_request_member e
            JOIN project p ON p.id=e.project_id AND p.organization_id=e.org_id
            WHERE e.org_id=? AND e.membership_id=? AND p.end_at>?
            """;
    private static final String REQUEST = """
            SELECT a.id,BIN_TO_UUID(a.public_id,0),BIN_TO_UUID(q.public_id,0),BIN_TO_UUID(p.public_id,0),
                   p.name,r.name,a.quantity,a.status,a.created_at,p.end_at,a.version
              FROM allocation a
              JOIN resource_requirement q ON q.id=a.requirement_id AND q.organization_id=a.organization_id
              JOIN project p ON p.id=q.project_id AND p.organization_id=a.organization_id
              JOIN resource r ON r.id=a.resource_id AND r.organization_id=a.organization_id
             WHERE a.organization_id=? AND a.requested_by_membership_id=? AND a.borrower_membership_id=?
               AND a.self_request_operation_id IS NOT NULL
            """;
    private final CpxCatalogPolicy policy;
    private final InventoryService inventory;
    private final JdbcTemplate jdbc;
    private final MemberLookup membership;
    private final ProjectRepository projects;
    private final ResourceRequirementRepository requirements;
    private final AllocationRepository allocations;
    private final C1AuditService audit;
    private final Clock clock;

    public CpxRequestService(CpxCatalogPolicy policy, InventoryService inventory, JdbcTemplate jdbc,
            MembershipRepository memberships, UserAccountRepository accounts, ProjectRepository projects,
            ResourceRequirementRepository requirements, AllocationRepository allocations, C1AuditService audit,
            @Qualifier("businessClock") Clock clock) {
        this.policy = policy;
        this.inventory = inventory;
        this.jdbc = jdbc;
        this.membership = new MemberLookup(memberships, accounts);
        this.projects = projects;
        this.requirements = requirements;
        this.allocations = allocations;
        this.audit = audit;
        this.clock = clock;
    }

    public WorkspacePage<ProjectChoice> requestableProjects(UUID orgId, int limit, String cursor) {
        Actor actor = actor(orgId, false);
        WorkspacePageWindow page = page(actor, limit, cursor, "requestable-projects", "");
        List<ProjectRow> rows = jdbc.query("""
                SELECT p.id,BIN_TO_UUID(p.public_id,0),p.name,p.end_at
                """ + ELIGIBLE_PROJECT + """
                  AND p.id>? AND EXISTS (SELECT 1 FROM resource_requirement q
                   JOIN resource r ON r.id=q.resource_id AND r.organization_id=q.organization_id
                   WHERE q.project_id=p.id AND q.organization_id=p.organization_id AND r.archived_at IS NULL)
                ORDER BY p.id LIMIT ?
                """, (rs, index) -> new ProjectRow(rs.getLong(1),
                        new ProjectChoice(UUID.fromString(rs.getString(2)), rs.getString(3), rs.getTimestamp(4).toLocalDateTime())),
                actor.organization().id, actor.membership().id, Timestamp.valueOf(now()), page.after(), limit + 1);
        return page.result(rows, ProjectRow::rowId, ProjectRow::choice);
    }

    public WorkspacePage<RequirementChoice> requestableRequirements(UUID orgId, UUID projectId, int limit, String cursor) {
        if (projectId == null) throw new C1ApiException(400, "VALIDATION_FAILED", "projectId is required.");
        Actor actor = actor(orgId, false);
        long org = actor.organization().id;
        Project project = projects.findByPublicIdAndOrganizationId(projectId, org).orElseThrow(CpxRequestService::notFound);
        requireGrant(actor, project);
        WorkspacePageWindow page = page(actor, limit, cursor, "requestable-requirements", projectId.toString());
        var rows = jdbc.query("""
                SELECT q.id,BIN_TO_UUID(q.public_id,0),r.name,r.type,q.quantity
                  FROM resource_requirement q
                  JOIN resource r ON r.id=q.resource_id AND r.organization_id=q.organization_id
                 WHERE q.organization_id=? AND q.project_id=? AND q.id>? AND r.archived_at IS NULL
                 ORDER BY q.id LIMIT ?
                """, (rs, index) -> new RequirementRow(rs.getLong(1), new RequirementChoice(
                        UUID.fromString(rs.getString(2)), rs.getString(3), rs.getString(4), rs.getInt(5))),
                org, project.id, page.after(), limit + 1);
        return page.result(rows, RequirementRow::rowId, RequirementRow::choice);
    }

    public WorkspacePage<SelfRequest> myRequests(UUID orgId, int limit, String cursor) {
        Actor actor = actor(orgId, false);
        WorkspacePageWindow page = page(actor, limit, cursor, "self-requests", "");
        long member = actor.membership().id;
        List<RequestRow> rows = jdbc.query(REQUEST + " AND a.id>? ORDER BY a.id LIMIT ?",
                (rs, index) -> requestRow(rs), actor.organization().id, member, member, page.after(), limit + 1);
        return page.result(rows, RequestRow::rowId, RequestRow::view);
    }

    public Inbox inbox(UUID orgId) {
        Actor actor = actor(orgId, false);
        long org = actor.organization().id;
        policy.requireSelected(org);
        long member = actor.membership().id;
        int self = jdbc.queryForObject("""
                SELECT COUNT(*) FROM allocation
                 WHERE organization_id=? AND requested_by_membership_id=? AND borrower_membership_id=?
                   AND self_request_operation_id IS NOT NULL AND status='PENDING'
                """, Integer.class, org, member, member);
        var role = actor.membership().role;
        if (role == Membership.Role.MEMBER) return new Inbox(self, null, null, null, null);
        Long assignedLead = role == Membership.Role.LEAD ? member : null;
        Timestamp sample = Timestamp.valueOf(now());
        return jdbc.queryForObject("""
                SELECT COALESCE(SUM(a.status='PENDING' AND p.end_at>?),0),
                       COALESCE(SUM(a.status='ISSUED'),0),
                       COALESCE(SUM(a.status='ISSUED' AND p.end_at<=?),0),
                       (SELECT COUNT(*) FROM resource_requirement q2
                          JOIN project p2 ON p2.id=q2.project_id AND p2.organization_id=q2.organization_id
                         WHERE q2.organization_id=? AND p2.end_at>?
                           AND (? IS NULL OR p2.lead_membership_id=?)
                           AND q2.quantity>COALESCE((SELECT SUM(a2.quantity) FROM allocation a2
                                  WHERE a2.organization_id=q2.organization_id AND a2.requirement_id=q2.id
                                    AND a2.status IN ('APPROVED','ISSUED','RETURNED','CONSUMED','SETTLED_WITH_LOSS')),0))
                  FROM allocation a
                  JOIN resource_requirement q ON q.id=a.requirement_id AND q.organization_id=a.organization_id
                  JOIN project p ON p.id=q.project_id AND p.organization_id=a.organization_id
                 WHERE a.organization_id=? AND (? IS NULL OR p.lead_membership_id=?)
                """, (rs, index) -> new Inbox(self, rs.getInt(1), rs.getInt(2), rs.getInt(3), rs.getInt(4)),
                sample, sample, org, sample, assignedLead, assignedLead, org, assignedLead, assignedLead);
    }

    public RequestEntitlement entitlement(UUID orgId, UUID projectId, UUID memberId) {
        if (memberId == null) throw new C1ApiException(400, "VALIDATION_FAILED", "membershipId is required.");
        Actor actor = actor(orgId, false);
        Project project = managerProject(actor, projectId);
        return entitlement(project, membership.find(project.organizationId, memberId));
    }

    public OperationResponse changeEntitlement(UUID orgId, UUID projectId, EntitlementChange body, String version,
            String key, String requestId) {
        Actor actor = actor(orgId, true);
        Project project = managerProject(actor, projectId);
        long org = project.organizationId;
        UUID operation = CpxCatalogService.requireOperation(body == null ? null : body.operationId());
        if (body.membershipId() == null || body.granted() == null)
            throw new C1ApiException(400, "VALIDATION_FAILED", "membershipId and granted are required.");
        Membership grantee = membership.find(org, body.membershipId());
        if (body.granted() && (!project.endAt.isAfter(now()) || !membership.active(grantee)))
            throw new C1ApiException(409, "ENTITLEMENT_INELIGIBLE", "Choose an active membership and an open project.");
        String route = "CPX:entitlement:" + projectId;
        var claim = inventory.accessClaim(actor, route, key, InventoryService.fingerprint(route + "|" + inventory.toJson(body)), operation);
        if (claim.replay() != null) return claim.replay();
        InventoryService.requireVersion(version, project.version);
        boolean current = hasGrant(org, project.id, grantee.id);
        if (current == body.granted()) throw new C1ApiException(409, "INVALID_STATE", "The entitlement already has that state.");
        jdbc.update(body.granted()
                ? "INSERT INTO project_request_member(org_id,project_id,membership_id) VALUES(?,?,?)"
                : "DELETE FROM project_request_member WHERE org_id=? AND project_id=? AND membership_id=?",
                org, project.id, grantee.id);
        if (jdbc.update("UPDATE project SET version=version+1 WHERE organization_id=? AND id=? AND version=?",
                org, project.id, project.version) != 1)
            throw new C1ApiException(412, "STALE_VERSION", "The project changed. Reload it before trying again.");
        audit.append(org, actor.userId(), body.granted() ? "REQUEST_ENTITLEMENT_GRANTED" : "REQUEST_ENTITLEMENT_REVOKED",
                "project_membership", project.publicId.toString().replace("-", "") + grantee.publicId.toString().replace("-", ""));
        long afterVersion = project.version + 1;
        return inventory.complete(claim, requestId, 200, new RequestEntitlement(project.publicId, grantee.publicId,
                body.granted(), afterVersion), InventoryService.etag(afterVersion));
    }

    public OperationResponse create(UUID orgId, CreateRequest body, String key, String requestId) {
        Actor actor = actor(orgId, true);
        UUID operation = CpxCatalogService.requireOperation(body == null ? null : body.operationId());
        if (body.requirementId() == null || body.quantity() == null)
            throw new C1ApiException(400, "VALIDATION_FAILED", "requirementId and quantity are required.");
        long org = actor.organization().id;
        var requirement = requirements.findByPublicIdAndOrganizationId(body.requirementId(), org).orElseThrow(CpxRequestService::notFound);
        Project project = projects.lockById(requirement.projectId, org).orElseThrow(CpxRequestService::notFound);
        requireGrant(actor, project);
        var claim = inventory.accessClaim(actor, "CPX:self-request", key, InventoryService.fingerprint(inventory.toJson(body)), operation);
        if (claim.replay() != null) return claim.replay();
        var allocation = inventory.persistRequest(actor, requirement, project, actor.membership().publicId, body.quantity(), null);
        jdbc.update("UPDATE allocation SET self_request_operation_id=UUID_TO_BIN(?,0) WHERE organization_id=? AND id=?",
                operation.toString(), org, allocation.id);
        audit.append(org, actor.userId(), "SELF_REQUEST_CREATED", "allocation", allocation.publicId.toString());
        return inventory.complete(claim, requestId, 201, read(actor, allocation.publicId), InventoryService.etag(allocation.version));
    }

    public OperationResponse cancel(UUID orgId, UUID id, UUID op, String version, String key, String requestId) {
        Actor actor = actor(orgId, true);
        read(actor, id);
        long org = actor.organization().id;
        UUID operation = CpxCatalogService.requireOperation(op);
        var observed = allocations.findOperationSnapshotByPublicId(id, org).orElseThrow(CpxRequestService::notFound);
        var locked = inventory.lockAllocation(new AllocationSnapshot(observed.getAllocationId(), observed.getProjectId(),
                observed.getResourceId(), observed.getRequirementId(), observed.getRequirementQuantity()), org);
        String route = "CPX:self-cancel:" + id;
        var claim = inventory.accessClaim(actor, route, key, InventoryService.fingerprint(route + "|" + operation), operation);
        if (claim.replay() != null) return claim.replay();
        var allocation = locked.allocation();
        InventoryService.requireVersion(version, allocation.version);
        if (allocation.status != AllocationStatus.PENDING)
            throw new C1ApiException(409, "INVALID_STATE", "Only your pending requests can be cancelled.");
        allocation.status = AllocationStatus.CANCELLED;
        allocation.cancelledAt = now();
        allocation.cancellationReason = "USER_REQUEST";
        allocations.saveAndFlush(allocation);
        audit.append(org, actor.userId(), "SELF_REQUEST_CANCELLED", "allocation", id.toString());
        return inventory.complete(claim, requestId, 200, read(actor, id), InventoryService.etag(allocation.version));
    }

    private SelfRequest read(Actor actor, UUID id) {
        long member = actor.membership().id;
        return jdbc.query(REQUEST + " AND a.public_id=UUID_TO_BIN(?,0)",
                rs -> { if (!rs.next()) throw notFound(); return requestRow(rs).view(); },
                actor.organization().id, member, member, id.toString());
    }

    private static RequestRow requestRow(java.sql.ResultSet rs) throws java.sql.SQLException {
        return new RequestRow(rs.getLong(1), new SelfRequest(UUID.fromString(rs.getString(2)), UUID.fromString(rs.getString(3)),
                UUID.fromString(rs.getString(4)), rs.getString(5), rs.getString(6), rs.getInt(7), rs.getString(8),
                rs.getTimestamp(9).toLocalDateTime(), rs.getTimestamp(10).toLocalDateTime(), rs.getLong(11)));
    }

    private Actor actor(UUID org, boolean mutation) {
        policy.requireEnabled();
        return inventory.lockPathOrganization(org, mutation);
    }

    private Project managerProject(Actor actor, UUID projectId) {
        InventoryService.requireProjectWriterRole(actor.membership());
        long org = actor.organization().id;
        Project project = projects.findByPublicIdAndOrganizationId(projectId, org).orElseThrow(CpxRequestService::notFound);
        InventoryService.requireProjectWriter(actor.membership(), project);
        return project;
    }

    private RequestEntitlement entitlement(Project project, Membership member) {
        return new RequestEntitlement(project.publicId, member.publicId,
                hasGrant(project.organizationId, project.id, member.id), project.version);
    }

    private void requireGrant(Actor actor, Project project) {
        if (!hasGrant(project.organizationId, project.id, actor.membership().id)) throw notFound();
        if (!project.endAt.isAfter(now())) throw new C1ApiException(409, "PROJECT_ENDED", "This project has ended.");
    }

    private boolean hasGrant(long org, long project, long member) {
        return Boolean.TRUE.equals(jdbc.queryForObject("""
                SELECT EXISTS(SELECT 1 FROM project_request_member WHERE org_id=? AND project_id=? AND membership_id=?)
                """, Boolean.class, org, project, member));
    }

    private LocalDateTime now() { return LocalDateTime.now(clock); }

    private static WorkspacePageWindow page(Actor actor, int limit, String cursor, String name, String filters) {
        return WorkspacePageWindow.of(limit, cursor, actor.organization().id, name, actor.membership().publicId
                + "|" + actor.membership().version + "|" + filters);
    }

    private static C1ApiException notFound() {
        return new C1ApiException(404, "NOT_FOUND", "The requested record was not found.");
    }

    private record MemberLookup(MembershipRepository memberships, UserAccountRepository accounts) {
        Membership find(long org, UUID id) {
            return memberships.findByOrganizationIdAndPublicId(org, id).orElseThrow(CpxRequestService::notFound);
        }
        boolean active(Membership member) {
            return member.status == Membership.Status.ACTIVE && accounts.findById(member.userId)
                    .filter(account -> account.status == UserAccount.Status.ACTIVE).isPresent();
        }
    }

    private record ProjectRow(long rowId, ProjectChoice choice) { }
    private record RequirementRow(long rowId, RequirementChoice choice) { }
    private record RequestRow(long rowId, SelfRequest view) { }
    public record ProjectChoice(UUID id, String name, LocalDateTime endAt) { }
    public record RequirementChoice(UUID id, String resourceName, String resourceType, int quantity) { }
    public record SelfRequest(UUID id, UUID requirementId, UUID projectId, String projectName, String resourceName,
            int quantity, String status, LocalDateTime createdAt, LocalDateTime projectEndsAt, long version) { }
    public record RequestEntitlement(UUID projectId, UUID membershipId, boolean granted, long version) { }
    public record EntitlementChange(UUID operationId, UUID membershipId, Boolean granted) { }
    public record CreateRequest(UUID operationId, UUID requirementId, Integer quantity) { }
    public record CancelRequest(UUID operationId) { }
    public record Inbox(int ownPendingRequests, Integer pendingApprovals, Integer issuedAllocations,
                        Integer overdueAllocations, Integer shortageRequirements) { }
}
