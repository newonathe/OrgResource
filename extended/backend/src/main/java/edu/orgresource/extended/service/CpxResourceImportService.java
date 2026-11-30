package edu.orgresource.extended.service;

import java.io.InputStream;
import java.sql.Timestamp;
import java.time.Clock;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;
import java.util.Locale;
import java.util.UUID;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;

import edu.orgresource.extended.api.ApiDtos.CreateResource;
import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.domain.ResourceType;
import edu.orgresource.extended.identity.C1AuditService;
import edu.orgresource.extended.service.InventoryService.Actor;
import edu.orgresource.extended.service.InventoryService.OperationResponse;

@Service
@Transactional(isolation = Isolation.READ_COMMITTED)
public class CpxResourceImportService {
    private static final String ROUTE = "CPX:csv-import";
    private static final int FORMAT = 1;
    private static final int PREVIEW_LIMIT = 50;
    private static final int ERROR_LIMIT = 100;

    private final InventoryService inventory;
    private final CpxCatalogPolicy policy;
    private final JdbcTemplate jdbc;
    private final C1AuditService audit;
    private final Clock clock;
    private final ObjectMapper json;

    public CpxResourceImportService(InventoryService inventory, CpxCatalogPolicy policy, JdbcTemplate jdbc,
            C1AuditService audit, @Qualifier("businessClock") Clock clock, ObjectMapper json) {
        this.inventory = inventory;
        this.policy = policy;
        this.jdbc = jdbc;
        this.audit = audit;
        this.clock = clock;
        this.json = json;
    }

    public Preview preview(UUID organizationId, InputStream file) {
        Actor actor = actor(organizationId, false);
        Parsed parsed = parse(actor, file, true);
        return new Preview(FORMAT, parsed.valid() ? HexFormat.of().formatHex(parsed.digest()) : null, parsed.valid(),
                parsed.count(), parsed.rows().size(), parsed.errors(),
                parsed.rows().subList(0, Math.min(PREVIEW_LIMIT, parsed.rows().size())),
                parsed.rows().size() > PREVIEW_LIMIT, parsed.errorsTruncated());
    }

    public OperationResponse commit(UUID organizationId, InputStream file, UUID operation, String digest,
            String key, String requestId) {
        Actor actor = actor(organizationId, true);
        CpxCatalogService.requireOperation(operation);
        InventoryService.validateIdempotencyKey(key);
        if (digest == null || !digest.matches("[a-f0-9]{64}"))
            throw new C1ApiException(400, "CSV_DIGEST_REQUIRED", "Confirm a valid preview digest.");
        long org = actor.organization().id;
        byte[] keyHash = InventoryService.fingerprint(key);
        Batch prior = batch(org, operation);
        Parsed input = parse(actor, file, prior == null);
        if (!input.valid() || !HexFormat.of().formatHex(input.digest()).equals(digest))
            throw new C1ApiException(409, "CSV_PREVIEW_CHANGED", "Preview the current file before committing.");
        if (prior != null) {
            if (prior.actor() != actor.userId() || !Arrays.equals(prior.digest(), input.digest()) || !Arrays.equals(prior.key(), keyHash))
                throw new C1ApiException(409, "OPERATION_ID_REUSED", "This operation cannot be used for this input.");
            return receipt(prior, operation, requestId);
        }
        if (Boolean.TRUE.equals(jdbc.queryForObject("""
                SELECT EXISTS(SELECT 1 FROM cpx_resource_import WHERE org_id=? AND actor_user_id=? AND key_hash=?)
                """, Boolean.class, org, actor.userId(), keyHash)))
            throw new C1ApiException(409, "IDEMPOTENCY_KEY_REUSED", "The key is already bound to an import.");

        var claim = inventory.accessClaim(actor, ROUTE, key, input.digest(), operation);
        if (claim.replay() != null) return claim.replay();
        LocalDateTime sample = LocalDateTime.now(clock);
        List<UUID> ids = new ArrayList<>();
        for (var row : input.rows()) {
            CreateResource resource = new CreateResource();
            resource.name = row.name(); resource.type = row.type(); resource.totalQuantity = row.totalQuantity();
            var created = inventory.initializeResource(actor, resource, null, UUID.randomUUID(), sample);
            jdbc.update("""
                    UPDATE resource SET steward_department_id=?,unit_label=?,category=?,location_label=?,description=?
                     WHERE organization_id=? AND id=?
                    """, row.stewardDepartmentId(), row.unit(), row.category(), row.location(), row.description(), org, created.id);
            ids.add(created.publicId);
        }
        jdbc.update("""
                INSERT INTO cpx_resource_import(org_id,operation_public_id,actor_user_id,key_hash,normalized_digest,
                    format_version,created_count,resource_public_ids,created_at)
                VALUES(?,UUID_TO_BIN(?,0),?,?,?,?,?,?,?)
                """, org, operation.toString(), actor.userId(), keyHash, input.digest(), FORMAT, ids.size(),
                inventory.toJson(ids), Timestamp.valueOf(audit.now()));
        audit.append(org, actor.userId(), "RESOURCE_IMPORT_COMMITTED", "resource_import", operation.toString());
        return inventory.complete(claim, requestId, 201, new Imported(operation, ids.size(), ids), null);
    }

    public OperationResponse readReceipt(UUID organizationId, UUID operation, String requestId) {
        Actor actor = actor(organizationId, false);
        Batch row = batch(actor.organization().id, operation);
        if (row == null || row.actor() != actor.userId())
            throw new C1ApiException(404, "NOT_FOUND", "The requested operation was not found.");
        OperationResponse saved = receipt(row, operation, requestId);
        return new OperationResponse(200, saved.json(), null);
    }

    private OperationResponse receipt(Batch row, UUID operation, String requestId) {
        try {
            var ids = List.of(json.readValue(row.ids(), UUID[].class));
            if (ids.size() != row.count()) throw new IllegalStateException("The import receipt count is inconsistent.");
            return new OperationResponse(201,
                    inventory.toJson(new edu.orgresource.extended.identity.IdentityDtos.Envelope<>(
                            new Imported(operation, row.count(), ids), requestId)), null);
        } catch (IllegalArgumentException | JsonProcessingException invalid) {
            throw new IllegalStateException("Unable to read the committed resource import receipt.");
        }
    }

    private Batch batch(long org, UUID operation) {
        return jdbc.query("""
                SELECT actor_user_id,key_hash,normalized_digest,created_count,CAST(resource_public_ids AS CHAR)
                  FROM cpx_resource_import WHERE org_id=? AND operation_public_id=UUID_TO_BIN(?,0)
                """, rs -> rs.next() ? new Batch(rs.getLong(1), rs.getBytes(2), rs.getBytes(3), rs.getInt(4), rs.getString(5)) : null,
                org, operation.toString());
    }

    private Actor actor(UUID org, boolean mutation) {
        policy.requireEnabled();
        Actor actor = inventory.lockPathOrganization(org, mutation);
        InventoryService.requireStockRole(actor.membership());
        return actor;
    }

    private Parsed parse(Actor actor, InputStream file, boolean checkExisting) {
        List<List<String>> raw = CpxCsvInput.read(file);
        List<Row> rows = new ArrayList<>();
        List<CsvError> errors = new ArrayList<>();
        var names = new HashSet<String>();
        long org = actor.organization().id;
        boolean truncated = false;
        for (int index = 0; index < raw.size(); index++) {
            int number = index + 2;
            try {
                Row row = normalize(org, number, raw.get(index));
                String nameKey = row.name().toLowerCase(Locale.ROOT);
                if (!names.add(nameKey)) throw invalid("name", "DUPLICATE_IN_FILE");
                if (checkExisting && Boolean.TRUE.equals(jdbc.queryForObject(
                        "SELECT EXISTS(SELECT 1 FROM resource WHERE organization_id=? AND name_key=?)",
                        Boolean.class, org, nameKey))) throw invalid("name", "RESOURCE_NAME_EXISTS");
                rows.add(row);
            } catch (CsvFieldException failure) {
                if (errors.size() < ERROR_LIMIT) errors.add(new CsvError(number, failure.column, failure.code));
                else truncated = true;
            }
        }
        byte[] digest = InventoryService.fingerprint(inventory.toJson(List.of(FORMAT, actor.organization().publicId, rows)));
        return new Parsed(raw.size(), rows, errors, truncated, digest);
    }

    private Row normalize(long org, int number, List<String> fields) {
        String name;
        try {
            String raw = text(fields.get(0), 100, "name");
            name = InventoryService.normalizeName(raw);
        } catch (C1ApiException invalid) {
            throw invalid("name", "INVALID_NAME");
        }
        ResourceType type;
        try { type = ResourceType.valueOf(fields.get(1).strip()); }
        catch (IllegalArgumentException invalid) { throw invalid("type", "INVALID_TYPE"); }
        String quantity = fields.get(2).strip();
        if (!quantity.matches("[0-9]{1,7}") || Integer.parseInt(quantity) > 1000000)
            throw invalid("quantity", "INVALID_QUANTITY");
        String department = text(fields.get(3), 100, "department");
        Long departmentId = department == null ? null : jdbc.query(
                "SELECT id FROM department WHERE organization_id=? AND name_key=?",
                rs -> rs.next() ? rs.getLong(1) : null, org, InventoryService.normalizeName(department).toLowerCase(Locale.ROOT));
        if (department != null && departmentId == null) throw invalid("department", "DEPARTMENT_NOT_FOUND");
        return new Row(number, name, type, Integer.parseInt(quantity), departmentId, text(fields.get(4), 32, "unit"),
                text(fields.get(5), 80, "category"), text(fields.get(6), 120, "location"), text(fields.get(7), 500, "description"));
    }

    private static String text(String value, int max, String column) {
        try { return CpxCatalogService.text(value, max, column); }
        catch (C1ApiException invalid) { throw invalid(column, "INVALID_FIELD"); }
    }

    private static CsvFieldException invalid(String column, String code) { return new CsvFieldException(column, code); }

    private static final class CsvFieldException extends RuntimeException {
        private final String column;
        private final String code;
        private CsvFieldException(String column, String code) { this.column = column; this.code = code; }
    }

    private record Batch(long actor, byte[] key, byte[] digest, int count, String ids) { }
    private record Parsed(int count, List<Row> rows, List<CsvError> errors, boolean errorsTruncated, byte[] digest) {
        boolean valid() { return errors.isEmpty() && !errorsTruncated; }
    }
    public record CsvError(int row, String column, String code) { }
    public record Row(int row, String name, ResourceType type, int totalQuantity, Long stewardDepartmentId,
                      String unit, String category, String location, String description) { }
    public record Preview(int formatVersion, String normalizedDigest, boolean valid, int rowCount, int validCount,
                          List<CsvError> errors, List<Row> preview, boolean previewTruncated, boolean errorsTruncated) { }
    public record Imported(UUID operationId, int createdCount, List<UUID> resourceIds) { }
}
