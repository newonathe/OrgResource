package edu.orgresource.extended.service;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.sql.Timestamp;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.UUID;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;

import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.repository.ProjectRepository;
import edu.orgresource.extended.repository.StockCustodySql;

@Service
public class CpxReportsService {
    private static final int MAX_ROWS = 1000;
    private static final int MAX_BYTES = 4 * 1024 * 1024;
    private static final ZoneId MANILA = ZoneId.of("Asia/Manila");
    private final CpxCatalogPolicy policy;
    private final ReportingComponent reporting;
    private final JdbcTemplate jdbc;
    private final ProjectRepository projects;
    private final DemoProvenance provenance;
    private final ObjectMapper json;
    private final Clock clock;

    public CpxReportsService(CpxCatalogPolicy policy, ReportingComponent reporting, JdbcTemplate jdbc,
            ProjectRepository projects, DemoProvenance provenance, ObjectMapper json, Clock clock) {
        this.policy = policy;
        this.reporting = reporting;
        this.jdbc = jdbc;
        this.projects = projects;
        this.provenance = provenance;
        this.json = json;
        this.clock = clock;
    }

    @Transactional(readOnly = true, isolation = Isolation.REPEATABLE_READ)
    public File export(UUID orgId, InputStream body) {
        policy.requireEnabled();
        long org = reporting.requireScope(orgId);
        Request input = parse(body);
        if (input == null || input.schemaVersion() != 1 || input.dataset() == null || input.format() == null)
            throw badRequest("Supply schema version 1, a supported dataset and a supported format.");
        int limit = input.limit() == null ? MAX_ROWS : input.limit();
        if (limit < 1 || limit > MAX_ROWS) throw badRequest("Limit must be from 1 to 1000.");
        Instant from = instant(input.from()), to = instant(input.to());
        if ((from == null) != (to == null) || from != null && !to.isAfter(from))
            throw badRequest("Provide an increasing pair of UTC range endpoints.");
        if (input.dataset() == Dataset.STOCK_RECONCILIATION && from != null)
            throw badRequest("Stock reconciliation is a current snapshot.");
        Long requestedProject = input.projectId() == null ? null : projects.findByPublicIdAndOrganizationId(input.projectId(), org)
                .orElseThrow(() -> new C1ApiException(404, "NOT_FOUND", "The requested project was not found.")).id;
        String filters = input.projectId() + "|" + from + "|" + to;
        var cursor = WorkspacePageWindow.of(Math.min(limit, 100), input.afterId(), org, "reports-" + input.dataset(), filters);
        var window = new WorkspacePageWindow(limit, cursor.after(), cursor.scope());
        Instant asOf = clock.instant();
        Timestamp snapshot = local(asOf);
        List<Row> rows = switch (input.dataset()) {
            case PROJECT_REQUIREMENTS -> requirements(org, requestedProject, local(from), local(to), snapshot, window);
            case ALLOCATION_CUSTODY -> custody(org, requestedProject, local(from), local(to), snapshot, window);
            case STOCK_RECONCILIATION -> reconciliation(org, requestedProject, snapshot, window);
        };
        var visible = window.result(rows, Row::id, Row::values);
        String first = visible.items().isEmpty() ? null : visible.items().getFirst().getFirst().toString();
        String last = visible.items().isEmpty() ? null : visible.items().getLast().getFirst().toString();
        var metadata = provenance.publicMetadata();
        Manifest manifest = new Manifest(1, input.dataset(), new Filters(input.projectId(), from, to), asOf,
                visible.items().size(), first, last, visible.nextCursor(), visible.nextCursor() == null, "SINGLE_REQUEST_SNAPSHOT",
                metadata.notice());
        byte[] bytes;
        try {
            bytes = input.format() == ReportingComponent.Format.CSV ? csv(manifest, visible.items())
                    : json.writeValueAsBytes(new Document(manifest, input.dataset().columns, visible.items()));
        } catch (JsonProcessingException failure) {
            throw new IllegalStateException("Could not prepare the report export.");
        }
        if (bytes.length > MAX_BYTES) throw ReportingComponent.exportTooLarge();
        return new File(input.dataset(), input.format(), bytes, manifest.nextCursor());
    }

    private Request parse(InputStream body) {
        if (body == null) throw badRequest("Provide a report request.");
        try (body) {
            byte[] bytes = body.readNBytes(1025);
            if (bytes.length > 1024) throw badRequest("The report request must be at most 1 KiB.");
            return json.readerFor(Request.class)
                    .with(com.fasterxml.jackson.databind.DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                    .with(com.fasterxml.jackson.databind.DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .readValue(bytes);
        } catch (IOException invalid) { throw badRequest("The report request is invalid."); }
    }

    private List<Row> requirements(long org, Long project, Timestamp from, Timestamp to, Timestamp now, WorkspacePageWindow window) {
        return jdbc.query("""
                SELECT q.id,BIN_TO_UUID(q.public_id,0),p.name,r.name,q.quantity,
                       COALESCE((SELECT SUM(a.quantity) FROM allocation a
                          WHERE a.organization_id=q.organization_id AND a.requirement_id=q.id
                            AND (a.status IN ('ISSUED','RETURNED','CONSUMED','SETTLED_WITH_LOSS')
                                 OR (a.status='APPROVED' AND p.end_at>?))),0)
                  FROM resource_requirement q
                  JOIN project p ON p.id=q.project_id AND p.organization_id=q.organization_id
                  JOIN resource r ON r.id=q.resource_id AND r.organization_id=q.organization_id
                 WHERE q.organization_id=? AND q.id>? AND (? IS NULL OR p.id=?)
                   AND (? IS NULL OR (p.start_at<? AND p.end_at>?))
                 ORDER BY q.id LIMIT ?
                """, (rs, index) -> {
                    int required = rs.getInt(5), covered = rs.getInt(6);
                    if (covered < 0 || covered > required) throw integrity();
                    return new Row(rs.getLong(1), List.of(rs.getString(2), rs.getString(3), rs.getString(4), required, covered, required - covered));
                }, now, org, window.after(), project, project, from, to, from, window.limit() + 1);
    }

    private List<Row> custody(long org, Long project, Timestamp from, Timestamp to, Timestamp now, WorkspacePageWindow window) {
        return jdbc.query("""
                SELECT a.id,BIN_TO_UUID(a.public_id,0),p.name,r.name,a.status,a.quantity,
                       IF(a.status='ISSUED',%s,0), a.status='ISSUED' AND p.end_at<=?
                  FROM allocation a
                  JOIN resource_requirement q ON q.id=a.requirement_id AND q.organization_id=a.organization_id
                  JOIN project p ON p.id=q.project_id AND p.organization_id=a.organization_id
                  JOIN resource r ON r.id=a.resource_id AND r.organization_id=a.organization_id
                 WHERE a.organization_id=? AND a.id>? AND (? IS NULL OR p.id=?)
                   AND (? IS NULL OR (a.created_at>=? AND a.created_at<?))
                 ORDER BY a.id LIMIT ?
                """.formatted(StockCustodySql.OUTSTANDING), (rs, index) -> new Row(rs.getLong(1), List.of(rs.getString(2), rs.getString(3), rs.getString(4),
                        rs.getString(5), rs.getInt(6), rs.getInt(7), rs.getBoolean(8))),
                now, org, window.after(), project, project, from, from, to, window.limit() + 1);
    }

    private List<Row> reconciliation(long org, Long project, Timestamp now, WorkspacePageWindow window) {
        return jdbc.query("""
                SELECT r.id,BIN_TO_UUID(r.public_id,0),r.name,r.type,r.total_quantity,
                       COALESCE((SELECT SUM(m.delta_total) FROM stock_movement m WHERE m.organization_id=r.organization_id AND m.resource_id=r.id),0),
                       COALESCE((SELECT SUM(m.delta_issued) FROM stock_movement m WHERE m.organization_id=r.organization_id AND m.resource_id=r.id),0),
                       COALESCE((SELECT SUM(a.quantity) FROM allocation a JOIN resource_requirement q
                                    ON q.id=a.requirement_id AND q.organization_id=a.organization_id
                                  JOIN project p ON p.id=q.project_id AND p.organization_id=a.organization_id
                                 WHERE a.organization_id=r.organization_id AND a.resource_id=r.id AND a.status='APPROVED' AND p.end_at>?),0),
                       COALESCE((SELECT SUM(%s) FROM allocation a
                                 WHERE a.organization_id=r.organization_id AND a.resource_id=r.id AND a.status='ISSUED'),0)
                  FROM resource r
                 WHERE r.organization_id=? AND r.id>? AND (? IS NULL OR EXISTS(
                       SELECT 1 FROM resource_requirement q WHERE q.organization_id=r.organization_id AND q.resource_id=r.id AND q.project_id=?))
                 ORDER BY r.id LIMIT ?
                """.formatted(StockCustodySql.OUTSTANDING), (rs, index) -> {
                    long total = rs.getLong(5), ledger = rs.getLong(6), issued = rs.getLong(7), holds = rs.getLong(8), custody = rs.getLong(9);
                    if (total != ledger || issued != custody || issued < 0 || holds < 0 || total < issued + holds
                            || ("CONSUMABLE".equals(rs.getString(4)) && issued != 0)) throw integrity();
                    return new Row(rs.getLong(1), List.of(rs.getString(2), rs.getString(3), rs.getString(4), total, ledger, holds, custody,
                            total - holds - custody));
                }, now, org, window.after(), project, project, window.limit() + 1);
    }

    private static byte[] csv(Manifest manifest, List<List<Object>> rows) {
        StringBuilder text = new StringBuilder("metadata,value\r\n");
        line(text, "dataset", manifest.dataset());
        line(text, "schemaVersion", manifest.schemaVersion());
        line(text, "asOfUtc", manifest.asOf());
        line(text, "projectId", manifest.filters().projectId());
        line(text, "fromUtc", manifest.filters().from());
        line(text, "toUtc", manifest.filters().to());
        line(text, "rowCount", manifest.rowCount());
        line(text, "firstId", manifest.firstId());
        line(text, "lastId", manifest.lastId());
        line(text, "nextCursor", manifest.nextCursor());
        line(text, "completeWithinFilter", manifest.completeWithinFilter());
        line(text, "consistency", manifest.consistency());
        line(text, "demoNotice", manifest.demoNotice());
        text.append("\r\n").append(String.join(",", manifest.dataset().columns)).append("\r\n");
        for (List<Object> row : rows) line(text, row.getFirst().toString(), row.subList(1, row.size()).toArray());
        return text.toString().getBytes(StandardCharsets.UTF_8);
    }

    private static void line(StringBuilder csv, String first, Object... rest) {
        csv.append(first);
        for (Object item : rest) ReportingComponent.cell(csv, item);
        csv.append("\r\n");
    }

    private static Instant instant(String text) {
        if (text == null) return null;
        try {
            if (text.length() > 30 || !text.endsWith("Z")) throw badRequest("Dates must specify UTC.");
            Instant value = Instant.parse(text);
            if (value.isBefore(Instant.parse("2000-01-01T00:00:00Z")) || value.isAfter(Instant.parse("2100-01-01T00:00:00Z")))
                throw badRequest("Use a date in the supported range 2000–2100.");
            return value;
        } catch (DateTimeParseException invalid) { throw badRequest("Use an ISO 8601 UTC timestamp."); }
    }

    private static Timestamp local(Instant value) {
        return value == null ? null : Timestamp.valueOf(LocalDateTime.ofInstant(value, MANILA));
    }

    private static C1ApiException badRequest(String message) { return new C1ApiException(400, "INVALID_REPORT_REQUEST", message); }
    private static C1ApiException integrity() {
        return new C1ApiException(500, "INVENTORY_INTEGRITY_FAILURE", "The report could not reconcile inventory.");
    }

    public enum Dataset {
        PROJECT_REQUIREMENTS("id", "projectName", "resourceName", "requiredQuantity", "coveredQuantity", "shortageQuantity"),
        ALLOCATION_CUSTODY("id", "projectName", "resourceName", "status", "quantity", "outstandingQuantity", "overdue"),
        STOCK_RECONCILIATION("id", "resourceName", "type", "totalQuantity", "ledgerTotal", "holds", "outstandingQuantity", "availableQuantity");
        private final List<String> columns;
        Dataset(String... columns) { this.columns = List.of(columns); }
    }
    public record Request(int schemaVersion, Dataset dataset, ReportingComponent.Format format, UUID projectId,
                          String from, String to, String afterId, Integer limit) { }
    public record Filters(UUID projectId, Instant from, Instant to) { }
    public record Manifest(int schemaVersion, Dataset dataset, Filters filters, Instant asOf, int rowCount,
                           String firstId, String lastId, String nextCursor, boolean completeWithinFilter, String consistency,
                           String demoNotice) { }
    public record Document(Manifest manifest, List<String> columns, List<List<Object>> rows) { }
    public record File(Dataset dataset, ReportingComponent.Format format, byte[] bytes, String nextCursor) { }
    private record Row(long id, List<Object> values) { }
}
