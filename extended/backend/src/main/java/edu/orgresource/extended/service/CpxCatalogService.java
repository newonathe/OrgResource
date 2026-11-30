package edu.orgresource.extended.service;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;

import edu.orgresource.extended.api.ApiDtos.WorkspacePage;
import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.domain.Resource;
import edu.orgresource.extended.domain.ResourceType;
import edu.orgresource.extended.identity.C1AuditService;
import edu.orgresource.extended.identity.Membership;
import edu.orgresource.extended.identity.Membership.Role;
import edu.orgresource.extended.identity.MembershipRepository;
import edu.orgresource.extended.identity.UserAccount;
import edu.orgresource.extended.identity.UserAccountRepository;
import edu.orgresource.extended.repository.AllocationRepository;
import edu.orgresource.extended.repository.DepartmentRepository;
import edu.orgresource.extended.repository.ResourceRepository;
import edu.orgresource.extended.service.InventoryService.Actor;
import edu.orgresource.extended.service.InventoryService.OperationResponse;

@Service
@Transactional(isolation = Isolation.READ_COMMITTED)
public class CpxCatalogService {
    private final CpxCatalogPolicy policy;
    private final InventoryService inventory;
    private final JdbcTemplate jdbc;
    private final MembershipRepository memberships;
    private final UserAccountRepository accounts;
    private final DepartmentRepository departments;
    private final ResourceRepository resources;
    private final AllocationRepository allocations;
    private final C1AuditService audit;
    private final Clock businessClock;

    public CpxCatalogService(CpxCatalogPolicy policy, InventoryService inventory, JdbcTemplate jdbc,
            MembershipRepository memberships, UserAccountRepository accounts, DepartmentRepository departments,
            ResourceRepository resources, AllocationRepository allocations, C1AuditService audit,
            @Qualifier("businessClock") Clock businessClock) {
        this.policy = policy;
        this.inventory = inventory;
        this.jdbc = jdbc;
        this.memberships = memberships;
        this.accounts = accounts;
        this.departments = departments;
        this.resources = resources;
        this.allocations = allocations;
        this.audit = audit;
        this.businessClock = businessClock;
    }

    public DepartmentAffiliation myDepartment(UUID orgId) {
        Actor actor = actor(orgId, false);
        return affiliation(actor.organization().id, actor.membership());
    }

    public DepartmentAffiliation memberDepartment(UUID orgId, UUID memberId) {
        Actor actor = actor(orgId, false);
        return affiliation(actor.organization().id, departmentTarget(actor, memberId));
    }

    public WorkspacePage<CatalogItem> catalog(UUID orgId, Long departmentId, String search, ResourceType type,
            boolean includeArchived, int limit, String cursor) {
        Actor actor = actor(orgId, false);
        if (includeArchived) InventoryService.requireStockRole(actor.membership());
        long org = actor.organization().id;
        requireDepartment(org, departmentId);
        String term = text(search, 100, "search");
        Membership member = actor.membership();
        var affiliation = affiliation(org, member).departmentId();
        boolean sharedOnly = affiliation == null && (member.role == Role.MEMBER || member.role == Role.LEAD);
        if (sharedOnly && departmentId != null) throw notFound();
        WorkspacePageWindow page = WorkspacePageWindow.of(limit, cursor, org, "catalog",
                member.publicId + "|" + member.version + "|" + departmentId + "|" + type + "|" + includeArchived + "|" + term);
        List<CatalogRow> rows = jdbc.query("""
                SELECT r.id, BIN_TO_UUID(r.public_id,0), r.name, r.type, r.total_quantity,
                       r.steward_department_id, d.name, r.category, r.unit_label, r.archived_at IS NOT NULL
                  FROM resource r
                  LEFT JOIN department d ON d.id=r.steward_department_id AND d.organization_id=r.organization_id
                 WHERE r.organization_id=? AND r.id>? AND (? OR r.archived_at IS NULL)
                   AND (NOT ? OR r.steward_department_id IS NULL)
                   AND (? IS NULL OR r.steward_department_id=?)
                   AND (? IS NULL OR r.type=?)
                   AND (? IS NULL OR LOCATE(LOWER(?), LOWER(r.name))>0)
                 ORDER BY r.id LIMIT ?
                """, (rs, index) -> new CatalogRow(rs.getLong(1), UUID.fromString(rs.getString(2)),
                        rs.getString(3), ResourceType.valueOf(rs.getString(4)), rs.getInt(5),
                        rs.getObject(6, Long.class), rs.getString(7), rs.getString(8), rs.getString(9), rs.getBoolean(10)),
                org, page.after(), includeArchived, sharedOnly, departmentId, departmentId,
                type == null ? null : type.name(), type == null ? null : type.name(), term, term, limit + 1);
        if (rows.isEmpty()) return page.result(rows, CatalogRow::rowId, row -> null);
        List<Long> ids = page.visible(rows).stream().map(CatalogRow::rowId).toList();
        Map<Long, Object[]> balances = allocations.findInventoryPageBalances(org, ids, LocalDateTime.now(businessClock)).stream()
                .collect(Collectors.toMap(item -> ((Number) item[0]).longValue(), item -> item));
        return page.result(rows, CatalogRow::rowId, row -> {
            boolean available = !row.archived() && C1Service.reconciledAvailability(
                    row.total(), row.type(), balances.get(row.rowId())) > 0;
            return new CatalogItem(row.id(), row.name(), row.type(), row.departmentId(), row.departmentName(),
                    row.category(), row.unit(), available ? "AVAILABLE" : "UNAVAILABLE", available, row.archived());
        });
    }

    public ResourceMetadata metadata(UUID orgId, UUID id) {
        Actor actor = actor(orgId, false);
        InventoryService.requireStockRole(actor.membership());
        return metadata(actor.organization().id, id, false);
    }

    public ResourceDetail detail(UUID orgId, UUID id) {
        Actor actor = actor(orgId, false);
        Resource resource = visibleResource(actor, id);
        ResourceMetadata data = metadata(actor.organization().id, id, false);
        String department = data.departmentId() == null ? null : departments.findByIdAndOrganizationId(
                data.departmentId(), actor.organization().id).orElseThrow(CpxCatalogService::notFound).name;
        boolean available = inventory.availableQuantity(resource, LocalDateTime.now(businessClock)) > 0;
        return new ResourceDetail(id, resource.name, resource.type, department, data.category(), data.unit(),
                available ? "AVAILABLE" : "UNAVAILABLE", resource.imageContentType != null);
    }

    public C1Service.ResourceImageContent image(UUID orgId, UUID id) {
        Resource resource = visibleResource(actor(orgId, false), id);
        byte[] bytes = resource.getImageBytes();
        if (resource.imageContentType == null || bytes == null) throw notFound();
        return new C1Service.ResourceImageContent(bytes.clone(), resource.imageContentType);
    }

    public ImageStatus uploadImage(UUID orgId, UUID id, byte[] bytes, String type, String expectedVersion) {
        Actor actor = actor(orgId, true);
        InventoryService.requireStockRole(actor.membership());
        long org = actor.organization().id;
        Resource resource = resources.lockByPublicIdAndOrganizationId(id, org).orElseThrow(CpxCatalogService::notFound);
        policy.requireActiveResource(org, resource.id);
        InventoryService.requireVersion(expectedVersion, resource.version);
        String verified = ResourceImageSupport.validate(bytes, type);
        resource.setImageBytes(bytes.clone());
        resource.imageContentType = verified;
        resources.saveAndFlush(resource);
        return new ImageStatus(verified, bytes.length, ResourceImageSupport.sha256(bytes), resource.version);
    }

    private Resource visibleResource(Actor actor, UUID id) {
        long org = actor.organization().id;
        policy.requireSelected(org);
        Resource resource = resources.findByPublicIdAndOrganizationId(id, org).orElseThrow(CpxCatalogService::notFound);
        ResourceMetadata data = metadata(org, id, false);
        Role role = actor.membership().role;
        if (data.archived() || (data.departmentId() != null && (role == Role.LEAD || role == Role.MEMBER)
                && affiliation(org, actor.membership()).departmentId() == null)) throw notFound();
        return resource;
    }

    public OperationResponse updateDepartment(UUID orgId, UUID memberId, DepartmentChange body,
            String key, String version, String requestId) {
        Actor actor = actor(orgId, true);
        long org = actor.organization().id;
        Membership member = departmentTarget(actor, memberId);
        UUID operation = requireOperation(body == null ? null : body.operationId());
        Long department = body.departmentId();
        requireDepartment(org, department);
        String route = "CPX:department:" + memberId;
        var claim = inventory.accessClaim(actor, route, key, InventoryService.fingerprint(route + "|" + department + "|" + operation), operation);
        if (claim.replay() != null) return claim.replay();
        InventoryService.requireVersion(version, member.version);
        jdbc.update("""
                UPDATE membership SET primary_department_id=?,version=version+1,updated_at=?
                 WHERE org_id=? AND id=?
                """, department, Timestamp.valueOf(audit.now()), org, member.id);
        audit.append(org, actor.userId(), "MEMBER_DEPARTMENT_CHANGED", "membership", memberId.toString());
        String departmentName = department == null ? null : departments.findByIdAndOrganizationId(department, org)
                .orElseThrow(CpxCatalogService::notFound).name;
        return inventory.complete(claim, requestId, 200,
                new DepartmentAffiliation(member.publicId, department, departmentName, member.version + 1),
                InventoryService.etag(member.version + 1));
    }

    public OperationResponse updateMetadata(UUID orgId, UUID id, MetadataChange body, String key, String version, String requestId) {
        Actor actor = actor(orgId, true);
        InventoryService.requireStockRole(actor.membership());
        long org = actor.organization().id;
        UUID operation = requireOperation(body == null ? null : body.operationId());
        requireDepartment(org, body.departmentId());
        var change = new MetadataChange(operation, body.departmentId(), text(body.unit(), 32, "unit"),
                text(body.category(), 80, "category"), text(body.location(), 120, "location"),
                text(body.description(), 500, "description"));
        ResourceMetadata stored = metadata(org, id, true);
        String route = "CPX:metadata:" + id;
        var claim = inventory.accessClaim(actor, route, key, InventoryService.fingerprint(route + "|" + inventory.toJson(change)), operation);
        if (claim.replay() != null) return claim.replay();
        InventoryService.requireVersion(version, stored.version());
        jdbc.update("""
                UPDATE resource SET steward_department_id=?,unit_label=?,category=?,location_label=?,description=?,version=version+1
                 WHERE organization_id=? AND public_id=UUID_TO_BIN(?,0)
                """, change.departmentId(), change.unit(), change.category(), change.location(), change.description(), org, id.toString());
        audit.append(org, actor.userId(), "RESOURCE_METADATA_CHANGED", "resource", id.toString());
        return inventory.complete(claim, requestId, 200, metadata(org, id, false), InventoryService.etag(stored.version() + 1));
    }

    public OperationResponse setArchive(UUID orgId, UUID id, boolean archive, UUID operationId, String key,
            String version, String requestId) {
        Actor actor = actor(orgId, true);
        InventoryService.requireStockRole(actor.membership());
        long org = actor.organization().id;
        UUID operation = requireOperation(operationId);
        ResourceMetadata stored = metadata(org, id, true);
        String route = (archive ? "CPX:archive:" : "CPX:unarchive:") + id;
        var claim = inventory.accessClaim(actor, route, key, InventoryService.fingerprint(route + "|" + operation), operation);
        if (claim.replay() != null) return claim.replay();
        InventoryService.requireVersion(version, stored.version());
        if (stored.archived() == archive)
            throw new C1ApiException(409, "INVALID_STATE", "The resource already has that lifecycle state.");
        Resource resource = resources.lockByPublicIdAndOrganizationId(id, org).orElseThrow(CpxCatalogService::notFound);
        LocalDateTime now = LocalDateTime.now(businessClock);
        inventory.availableQuantity(resource, now);
        if (archive && hasUnresolvedWork(org, resource.id, now))
            throw new C1ApiException(409, "RESOURCE_IN_USE", "Resolve active requirements, holds and issued custody before archiving.");
        jdbc.update("UPDATE resource SET archived_at=?,version=version+1 WHERE organization_id=? AND id=?",
                archive ? Timestamp.valueOf(audit.now()) : null, org, resource.id);
        audit.append(org, actor.userId(), archive ? "RESOURCE_ARCHIVED" : "RESOURCE_RESTORED", "resource", id.toString());
        return inventory.complete(claim, requestId, 200, metadata(org, id, false), InventoryService.etag(stored.version() + 1));
    }

    private boolean hasUnresolvedWork(long org, long id, LocalDateTime sample) {
        Timestamp now = Timestamp.valueOf(sample);
        return Boolean.TRUE.equals(jdbc.queryForObject("""
                SELECT EXISTS(
                    SELECT 1 FROM allocation a
                      JOIN resource_requirement q ON a.requirement_id=q.id AND q.organization_id=a.organization_id
                      JOIN project p ON p.id=q.project_id AND p.organization_id=q.organization_id
                     WHERE a.organization_id=? AND a.resource_id=?
                       AND (a.status='ISSUED' OR (a.status='APPROVED' AND p.end_at>?))
                ) OR EXISTS(
                    SELECT 1 FROM resource_requirement q
                      JOIN project p ON p.id=q.project_id AND p.organization_id=q.organization_id
                     WHERE q.organization_id=? AND q.resource_id=? AND p.end_at>?
                       AND q.quantity>COALESCE((
                          SELECT SUM(a.quantity) FROM allocation a WHERE a.organization_id=q.organization_id
                             AND a.requirement_id=q.id AND a.status IN ('APPROVED','ISSUED','RETURNED','CONSUMED','SETTLED_WITH_LOSS')),0)
                )
                """, Boolean.class, org, id, now, org, id, now));
    }

    private Actor actor(UUID org, boolean mutation) {
        policy.requireEnabled();
        return inventory.lockPathOrganization(org, mutation);
    }

    private Membership departmentTarget(Actor actor, UUID id) {
        Role role = actor.membership().role;
        if (role != Role.OWNER && role != Role.ADMIN) throw forbidden();
        Membership member = memberships.findByOrganizationIdAndPublicId(actor.organization().id, id)
                .filter(row -> row.status == Membership.Status.ACTIVE).orElseThrow(CpxCatalogService::notFound);
        if (role == Role.ADMIN && (member.role == Role.OWNER || member.role == Role.ADMIN)) throw forbidden();
        accounts.findById(member.userId).filter(account -> account.status == UserAccount.Status.ACTIVE)
                .orElseThrow(CpxCatalogService::notFound);
        return member;
    }

    private DepartmentAffiliation affiliation(long org, Membership member) {
        return jdbc.query("""
                SELECT m.primary_department_id, d.name
                  FROM membership m LEFT JOIN department d ON d.id=m.primary_department_id AND d.organization_id=m.org_id
                 WHERE m.org_id=? AND m.id=?
                """, rs -> {
                    if (!rs.next()) throw notFound();
                    return new DepartmentAffiliation(member.publicId, rs.getObject(1, Long.class), rs.getString(2), member.version);
                }, org, member.id);
    }

    private ResourceMetadata metadata(long org, UUID id, boolean lock) {
        return jdbc.query("""
                SELECT name,steward_department_id,unit_label,category,location_label,description,
                       archived_at IS NOT NULL,version
                  FROM resource WHERE organization_id=? AND public_id=UUID_TO_BIN(?,0)
                """ + (lock ? " FOR UPDATE" : ""), rs -> {
                    if (!rs.next()) throw notFound();
                    return new ResourceMetadata(id, rs.getString(1), rs.getObject(2, Long.class), rs.getString(3),
                            rs.getString(4), rs.getString(5), rs.getString(6), rs.getBoolean(7), rs.getLong(8));
                }, org, id.toString());
    }

    private void requireDepartment(long org, Long id) {
        if (id == null) return;
        if (id <= 0) throw new C1ApiException(400, "VALIDATION_FAILED", "departmentId must be positive.");
        if (departments.findByIdAndOrganizationId(id, org).isEmpty()) throw notFound();
    }

    static String text(String value, int limit, String name) {
        if (value == null) return null;
        if (value.length() > limit || value.codePoints().anyMatch(Character::isISOControl))
            throw new C1ApiException(400, "VALIDATION_FAILED", name + " contains invalid text or exceeds its maximum length.");
        String trimmed = value.strip();
        return trimmed.isEmpty() ? null : trimmed;
    }

    static UUID requireOperation(UUID id) {
        if (id == null) throw new C1ApiException(400, "VALIDATION_FAILED", "An operationId is required.");
        return id;
    }

    private static C1ApiException notFound() {
        return new C1ApiException(404, "NOT_FOUND", "The requested record was not found.");
    }

    private static C1ApiException forbidden() {
        return new C1ApiException(403, "FORBIDDEN", "The current membership cannot perform this action.");
    }

    private record CatalogRow(long rowId, UUID id, String name, ResourceType type, int total,
                              Long departmentId, String departmentName, String category, String unit, boolean archived) { }
    public record CatalogItem(UUID id, String name, ResourceType type, Long departmentId, String departmentName,
                              String category, String unit, String availability, boolean requestable, boolean archived) { }
    public record DepartmentAffiliation(UUID membershipId, Long departmentId, String departmentName, long version) { }
    public record DepartmentChange(UUID operationId, Long departmentId) { }
    public record ResourceMetadata(UUID id, String name, Long departmentId, String unit, String category, String location,
                                   String description, boolean archived, long version) { }
    public record MetadataChange(UUID operationId, Long departmentId, String unit, String category, String location, String description) { }
    public record LifecycleChange(UUID operationId) { }
    public record ResourceDetail(UUID id, String name, ResourceType type, String departmentName, String category,
                                 String unit, String availability, boolean imageAvailable) { }
    public record ImageStatus(String contentType, int size, String sha256, long version) { }
}
