package edu.orgresource.extended.service;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.LocalDateTime;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.TreeMap;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;

import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.domain.ResourceType;
import edu.orgresource.extended.repository.ResourceRepository;
import edu.orgresource.extended.repository.StockCustodySql;
import edu.orgresource.extended.security.C1OrganizationContext;

@Service
public class CpxForecastService {
    private static final int MAX_COMMITMENTS = 10000;
    private final CpxCatalogPolicy policy;
    private final InventoryService inventory;
    private final C1OrganizationContext context;
    private final ResourceRepository resources;
    private final JdbcTemplate jdbc;
    private final Clock clock;

    public CpxForecastService(CpxCatalogPolicy policy, InventoryService inventory, C1OrganizationContext context,
            ResourceRepository resources, JdbcTemplate jdbc, @Qualifier("businessClock") Clock clock) {
        this.policy = policy;
        this.inventory = inventory;
        this.context = context;
        this.resources = resources;
        this.jdbc = jdbc;
        this.clock = clock;
    }

    @Transactional(isolation = Isolation.READ_COMMITTED)
    public Forecast forecast(UUID orgId, UUID resourceId, String startAt, String endAt) {
        policy.requireEnabled();
        var actor = inventory.lockPathOrganization(orgId, false);
        InventoryService.requireStockRole(actor.membership());
        long org = actor.organization().id;
        if (context.currentOrganizationId() != org) throw notFound();
        var resource = resources.findByPublicIdAndOrganizationId(resourceId, org).orElseThrow(CpxForecastService::notFound);
        policy.requireActiveResource(org, resource.id);
        LocalDateTime now = LocalDateTime.now(clock).withNano(0);
        LocalDateTime start = parse(startAt), end = parse(endAt);
        if (start.isBefore(now) || !end.isAfter(start) || end.isAfter(now.plusDays(90)))
            throw new C1ApiException(400, "INVALID_FORECAST_RANGE", "Choose a future range within the next 90 days.");
        int available = inventory.availableQuantity(resource, now);
        List<Commitment> plans = jdbc.query("""
                SELECT p.start_at,p.end_at,IF(a.status='ISSUED',%s,a.quantity),a.status='ISSUED'
                  FROM allocation a
                  JOIN resource_requirement q ON q.id=a.requirement_id AND q.organization_id=a.organization_id
                  JOIN project p ON p.id=q.project_id AND p.organization_id=a.organization_id
                 WHERE a.organization_id=? AND a.resource_id=? AND a.status IN ('APPROVED','ISSUED')
                   AND p.start_at<? AND p.end_at>? ORDER BY a.id LIMIT ?
                """.formatted(StockCustodySql.OUTSTANDING), (rs, index) -> new Commitment(rs.getTimestamp(1).toLocalDateTime(),
                        rs.getTimestamp(2).toLocalDateTime(), rs.getLong(3), rs.getBoolean(4)),
                org, resource.id, Timestamp.valueOf(end), Timestamp.valueOf(start), MAX_COMMITMENTS + 1);
        if (plans.size() > MAX_COMMITMENTS)
            throw new C1ApiException(413, "FORECAST_SCOPE_TOO_LARGE", "Choose a smaller forecast interval.");
        var custody = jdbc.queryForObject("""
                SELECT COALESCE(SUM(%1$s),0),COALESCE(SUM(CASE WHEN p.end_at<=? THEN %1$s ELSE 0 END),0)
                  FROM allocation a
                  JOIN resource_requirement q ON q.id=a.requirement_id AND q.organization_id=a.organization_id
                  JOIN project p ON p.id=q.project_id AND p.organization_id=a.organization_id
                 WHERE a.organization_id=? AND a.resource_id=? AND a.status='ISSUED'
                """.formatted(StockCustodySql.OUTSTANDING), (rs, index) -> new Custody(rs.getLong(1), rs.getLong(2)),
                Timestamp.valueOf(now), org, resource.id);
        long scheduledPeak = peak(plans, start, end);
        long approvedPeak = peak(plans.stream().filter(item -> !item.issued()).toList(), start, end);
        if (custody == null || custody.issued() < 0 || custody.overdue() < 0 || custody.overdue() > custody.issued()
                || resource.totalQuantity < custody.issued() + approvedPeak) throw integrity();
        int conservative = Math.min(available, Math.toIntExact(resource.totalQuantity - custody.issued() - approvedPeak));
        List<String> assumptions = resource.type == ResourceType.REUSABLE
                ? List.of("Intervals use Philippine time and exclude the end instant.",
                        "Planned release times are estimates. Issued items remain unavailable until settled.",
                        "The conservative result does not add expected returns or presume existing holds will lapse.")
                : List.of("No replenishment is assumed. Existing holds reduce the stock physically available now.");
        return new Forecast(now, start, end, resource.totalQuantity, available, scheduledPeak, conservative,
                custody.overdue(), assumptions, false);
    }

    static long peak(List<Commitment> plans, LocalDateTime start, LocalDateTime end) {
        var events = new TreeMap<LocalDateTime, Long>();
        for (var item : plans) {
            if (item.quantity() < 1 || !item.end().isAfter(item.start())) throw integrity();
            LocalDateTime first = item.start().isAfter(start) ? item.start() : start;
            LocalDateTime last = item.end().isBefore(end) ? item.end() : end;
            if (!last.isAfter(first)) continue;
            events.merge(first, item.quantity(), Math::addExact);
            events.merge(last, -item.quantity(), Math::addExact);
        }
        long maximum = 0, current = 0;
        for (long change : events.values()) {
            current = Math.addExact(current, change);
            maximum = Math.max(maximum, current);
        }
        return maximum;
    }

    private static LocalDateTime parse(String value) {
        try {
            if (value == null || value.length() != 19) throw new DateTimeParseException("Invalid local time", "", 0);
            return LocalDateTime.parse(value);
        } catch (DateTimeParseException invalid) {
            throw new C1ApiException(400, "INVALID_FORECAST_RANGE", "Use Manila local YYYY-MM-DDTHH:mm:ss.");
        }
    }

    private static C1ApiException integrity() { return new C1ApiException(500, "INVENTORY_INTEGRITY_FAILURE", "Custody could not be reconciled."); }
    private static C1ApiException notFound() { return new C1ApiException(404, "NOT_FOUND", "The requested resource was not found."); }

    record Commitment(LocalDateTime start, LocalDateTime end, long quantity, boolean issued) { }
    private record Custody(long issued, long overdue) { }
    public record Forecast(LocalDateTime asOf, LocalDateTime startAt, LocalDateTime endAt, int totalQuantity,
                           int currentAvailableQuantity, long plannedPeakCommitment, int conservativeAvailableQuantity,
                           long overdueOutstandingQuantity, List<String> assumptions, boolean guaranteed) { }
}
