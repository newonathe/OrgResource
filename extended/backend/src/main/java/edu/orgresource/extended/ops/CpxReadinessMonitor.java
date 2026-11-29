package edu.orgresource.extended.ops;

import java.io.IOException;
import java.sql.Connection;
import java.sql.SQLException;
import java.time.Duration;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import javax.sql.DataSource;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.SingleConnectionDataSource;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.service.DemoProvenance;
import jakarta.annotation.PreDestroy;

@Component
@ConditionalOnWebApplication(type = ConditionalOnWebApplication.Type.SERVLET)
@ConditionalOnProperty(name = "c1.ops.health.enabled", havingValue = "true")
public class CpxReadinessMonitor {
    private static final Logger LOG = LoggerFactory.getLogger(CpxReadinessMonitor.class);
    private static final long MAX_AGE_NANOS = Duration.ofSeconds(10).toNanos();
    private final DataSource dataSource;
    private final CpxMigrationInventory migrations;
    private final ScheduledExecutorService sampler = Executors.newSingleThreadScheduledExecutor(
            Thread.ofPlatform().daemon().name("cpx-readiness").factory());
    private volatile Sample sample = new Sample(State.STARTING, 0);
    private long attempted;
    private long succeeded;

    public CpxReadinessMonitor(DataSource dataSource,
            @Value("${spring.flyway.locations:classpath:db/migration}") String locations) {
        this.dataSource = dataSource;
        this.migrations = loadInventory(locations);
    }

    @EventListener(ApplicationReadyEvent.class)
    void start() {
        sampler.scheduleWithFixedDelay(this::sampleReadiness, 0, 5, TimeUnit.SECONDS);
    }

    @PreDestroy
    void stop() {
        sampler.shutdownNow();
    }

    boolean isReady() {
        Sample snapshot = sample;
        return snapshot.state() == State.READY && System.nanoTime() - snapshot.observedAt() < MAX_AGE_NANOS;
    }

    private void sampleReadiness() {
        State state = check();
        attempted++;
        if (state == State.READY) succeeded++;
        State previous = sample.state();
        sample = new Sample(state, System.nanoTime());
        if (previous != state)
            LOG.info("Extended C readiness changed: {} (attempted={}, succeeded={}, failed={})",
                    state, attempted, succeeded, attempted - succeeded);
    }

    private State check() {
        if (migrations == null) return State.PACKAGE_UNAVAILABLE;
        try (Connection connection = dataSource.getConnection()) {
            int previousTimeout = connection.getNetworkTimeout();
            connection.setNetworkTimeout(Runnable::run, 2_000);
            try {
                if (!migrations.matches(connection)) return State.SCHEMA_UNAVAILABLE;
                JdbcTemplate probe = new JdbcTemplate(new SingleConnectionDataSource(connection, true));
                probe.setQueryTimeout(2);
                if (!Boolean.TRUE.equals(probe.queryForObject(
                        "SELECT EXISTS (SELECT 1 FROM organization LIMIT 1)", Boolean.class)))
                    return State.PROVENANCE_UNAVAILABLE;
                new DemoProvenance(probe).publicMetadata();
                return State.READY;
            } finally {
                connection.setNetworkTimeout(Runnable::run, previousTimeout);
            }
        } catch (C1ApiException rejectedMetadata) {
            return State.PROVENANCE_UNAVAILABLE;
        } catch (SQLException | RuntimeException unavailableDependency) {
            // Driver errors may carry credentials or internal names. Log only fixed state names.
            return State.DATABASE_UNAVAILABLE;
        }
    }

    private static CpxMigrationInventory loadInventory(String locations) {
        try {
            return CpxMigrationInventory.load(locations);
        } catch (RuntimeException | IOException unsupportedPackage) {
            return null;
        }
    }

    private enum State { STARTING, READY, PACKAGE_UNAVAILABLE, DATABASE_UNAVAILABLE, SCHEMA_UNAVAILABLE, PROVENANCE_UNAVAILABLE }
    private record Sample(State state, long observedAt) { }
}
