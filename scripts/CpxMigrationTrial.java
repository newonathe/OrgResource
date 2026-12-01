import com.mysql.cj.jdbc.MysqlDataSource;
import org.flywaydb.core.Flyway;
import org.flywaydb.core.api.MigrationInfo;
import ch.qos.logback.classic.Level;
import ch.qos.logback.classic.LoggerContext;
import org.slf4j.LoggerFactory;

import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Verification prototype. It accepts only disposable fictional MySQL on loopback. */
public final class CpxMigrationTrial {
    private record Entry(String script, int checksum) {}

    private static final List<Entry> MIGRATIONS = List.of(
        new Entry("V1__extended_c1_baseline.sql", 487101009),
        new Entry("V2__spring_session_jdbc_mysql.sql", 1612800101),
        new Entry("V3__atomic_inventory_ledger.sql", 333923465),
        new Entry("V4__c3_contact_images_and_reminders.sql", -624773265),
        new Entry("V5__c4_reminder_dispatch_boundary.sql", -1988611187),
        new Entry("V6__c8_project_leads_and_linked_borrowers.sql", 1805794784),
        new Entry("V7__c8_local_demo_provenance.sql", -437190484),
        new Entry("V8__catalog_and_department_affiliation.sql", -95515825),
        new Entry("V9__self_request_identity.sql", -2087600430),
        new Entry("V10__durable_resource_import.sql", 290369751),
        new Entry("V11__repeatable_stock_settlements.sql", -23050668)
    );
    private static final Set<String> V7 = Set.of(
        "organization", "user_account", "local_credential", "account_recovery_code",
        "membership", "invitation", "ownership_transfer", "audit_event", "department",
        "project", "resource", "resource_requirement", "allocation", "stock_movement",
        "idempotency_key", "flyway_schema_history", "SPRING_SESSION", "SPRING_SESSION_ATTRIBUTES"
    );
    private static final String LEASE = "orgresource-cpx-v7-v11";
    private static String phase = "INPUT";

    public static void main(String[] args) {
        try {
            run(args, System.getenv());
        } catch (Exception failure) {
            // Driver and Flyway messages may contain endpoint, account, and SQL details.
            System.err.println("CPX_TRIAL_STOPPED_" + phase);
            System.exit(1);
        }
    }

    private static void run(String[] args, Map<String, String> env) throws Exception {
        require(args.length == 1 && Set.of("--probe-fictional", "--apply-fictional").contains(args[0]));
        String schema = input(env, "CPX_TRIAL_SCHEMA");
        String user = input(env, "CPX_TRIAL_USER");
        String password = input(env, "CPX_TRIAL_PASSWORD");
        String uuid = UUID.fromString(input(env, "CPX_TRIAL_UUID")).toString();
        int port = Integer.parseInt(input(env, "CPX_TRIAL_PORT"));
        require(schema.matches("orgresource_cpx_[a-f0-9]{12}")
            && user.matches("orgresource_migrator_[a-f0-9]{8}")
            && port >= 1024 && port <= 65535);
        require(("FICTIONAL " + schema + " " + uuid).equals(env.get("CPX_TRIAL_CONFIRM")));
        Path trust = Path.of(input(env, "CPX_TRIAL_TRUSTSTORE")).toAbsolutePath();
        require(Files.isRegularFile(trust));
        phase = "TARGET";
        var ds = new CheckedDataSource(schema, uuid, user, password);
        ds.setServerName("127.0.0.1");
        ds.setPortNumber(port);
        ds.setDatabaseName(schema);
        ds.setConnectTimeout(5000);
        ds.setSocketTimeout(15000);
        ds.setSslMode("VERIFY_IDENTITY");
        ds.setTrustCertificateKeyStoreUrl(trust.toUri().toASCIIString());
        ds.setTrustCertificateKeyStoreType("PKCS12");
        ds.setTrustCertificateKeyStorePassword("changeit");
        ds.setFallbackToSystemTrustStore(false);
        ((LoggerContext) LoggerFactory.getILoggerFactory()).getLogger("ROOT").setLevel(Level.OFF);
        ds.setLogger("com.mysql.cj.log.NullLogger");
        var flyway = Flyway.configure().dataSource(ds).schemas(schema).createSchemas(false)
            .locations("classpath:db/migration", "classpath:db/cpx-migration")
            .failOnMissingLocations(true).validateMigrationNaming(true).baselineOnMigrate(false).cleanDisabled(true)
            .outOfOrder(false).validateOnMigrate(true).connectRetries(0).lockRetryCount(0).load();
        try (Connection locked = ds.getConnection()) {
            phase = "LEASE";
            require(selectInt(locked, "SELECT GET_LOCK('" + LEASE + "', 0)") == 1);
            phase = "V7_BASELINE";
            checkDatabase(locked, 7);
            checkPending(flyway);
            require(selectInt(locked, "SELECT IS_USED_LOCK('" + LEASE + "') = CONNECTION_ID()") == 1);
            if (args[0].equals("--probe-fictional")) {
                System.out.println("CPX_TRIAL_V7_PROBE_OK");
                return;
            }
            // From here on, a failure can mean committed DDL. Inspect and recover before retrying.
            phase = "DDL_UNCERTAIN";
            require(flyway.migrate().migrationsExecuted == 4);
            phase = "V11_POSTFLIGHT";
            checkDatabase(locked, 11);
            flyway.validate();
            require(flyway.info().pending().length == 0);
            require(selectInt(locked, "SELECT IS_USED_LOCK('" + LEASE + "') = CONNECTION_ID()") == 1);
            System.out.println("CPX_TRIAL_V11_HISTORY_AND_TABLES_OK");
        }
    }

    private static void checkPending(Flyway flyway) throws SQLException {
        var info = flyway.info();
        MigrationInfo[] applied = info.applied();
        require(applied.length == 7);
        for (int index = 0; index < applied.length; index++) {
            Entry expected = MIGRATIONS.get(index);
            require(expected.script.equals(applied[index].getScript())
                && Integer.valueOf(expected.checksum).equals(applied[index].getResolvedChecksum()));
        }
        MigrationInfo[] pending = info.pending();
        require(pending.length == 4);
        for (int index = 0; index < pending.length; index++) {
            int version = index + 8;
            Entry expected = MIGRATIONS.get(version - 1);
            var found = pending[index];
            require(Integer.toString(version).equals(found.getVersion().getVersion())
                && expected.script.equals(found.getScript())
                && Integer.valueOf(expected.checksum).equals(found.getChecksum()));
        }
    }

    private static void checkDatabase(Connection connection, int version) throws SQLException {
        try (var sql = connection.createStatement();
             var history = sql.executeQuery("SELECT installed_rank,version,type,script,checksum,success"
                 + " FROM flyway_schema_history ORDER BY installed_rank")) {
            for (int rank = 1; rank <= version; rank++) {
                Entry expected = MIGRATIONS.get(rank - 1);
                require(history.next() && history.getInt(1) == rank
                    && Integer.toString(rank).equals(history.getString(2)) && "SQL".equals(history.getString(3))
                    && expected.script.equals(history.getString(4))
                    && Integer.valueOf(expected.checksum).equals(history.getObject(5, Integer.class))
                    && history.getBoolean(6));
            }
            require(!history.next());
        }
        int candidateColumns = selectInt(connection, """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                 WHERE TABLE_SCHEMA = DATABASE() AND (
                    (TABLE_NAME = 'membership' AND COLUMN_NAME = 'primary_department_id')
                    OR (TABLE_NAME = 'resource' AND COLUMN_NAME IN
                        ('steward_department_id','unit_label','category','location_label','description','archived_at'))
                    OR (TABLE_NAME = 'allocation' AND COLUMN_NAME = 'self_request_operation_id')
                    OR (TABLE_NAME = 'stock_movement' AND COLUMN_NAME = 'singleton_kind'))
                """);
        require(candidateColumns == (version == 7 ? 0 : 9));
        int originalSingletonIndex = selectInt(connection, """
                SELECT COUNT(DISTINCT INDEX_NAME) FROM information_schema.STATISTICS
                 WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'stock_movement'
                   AND INDEX_NAME = 'uk_stock_movement_allocation_kind'
                """);
        require(originalSingletonIndex == (version == 7 ? 1 : 0));
        var expected = new HashSet<>(V7);
        if (version == 11) expected.addAll(Set.of("project_request_member", "cpx_resource_import"));
        int caseMode = selectInt(connection, "SELECT @@lower_case_table_names");
        require(caseMode >= 0 && caseMode <= 2);
        if (caseMode == 1) {
            expected.removeAll(Set.of("SPRING_SESSION", "SPRING_SESSION_ATTRIBUTES"));
            expected.addAll(Set.of("spring_session", "spring_session_attributes"));
        }
        try (var sql = connection.createStatement();
             var tables = sql.executeQuery("SELECT TABLE_NAME,TABLE_TYPE,ENGINE FROM information_schema.TABLES"
                 + " WHERE TABLE_SCHEMA = DATABASE()")) {
            while (tables.next()) {
                String name = tables.getString(1);
                require(name.matches("[A-Za-z0-9_]+")
                    && expected.remove(name) && "BASE TABLE".equals(tables.getString(2))
                    && "InnoDB".equalsIgnoreCase(tables.getString(3)));
            }
            require(expected.isEmpty());
        }
    }

    private static int selectInt(Connection connection, String query) throws SQLException {
        try (var statement = connection.createStatement(); var result = statement.executeQuery(query)) {
            require(result.next());
            int value = result.getInt(1);
            require(!result.wasNull() && !result.next());
            return value;
        }
    }

    private static String input(Map<String, String> env, String key) throws SQLException {
        String value = env.get(key);
        require(value != null && !value.isBlank());
        return value;
    }

    private static void require(boolean condition) throws SQLException {
        if (!condition) throw new SQLException("Migration trial contract failed");
    }

    private static final class CheckedDataSource extends MysqlDataSource {
        private final String schema;
        private final String uuid;
        private final String user;
        private final String password;

        CheckedDataSource(String schema, String uuid, String user, String password) {
            this.schema = schema;
            this.uuid = uuid;
            this.user = user;
            this.password = password;
        }

        @Override
        public Connection getConnection() throws SQLException {
            return getConnection(user, password);
        }

        @Override
        public Connection getConnection(String requestedUser, String requestedPassword) throws SQLException {
            require(user.equals(requestedUser) && password.equals(requestedPassword));
            Connection connection = super.getConnection(requestedUser, requestedPassword);
            boolean accepted = false;
            try {
                try (var sql = connection.createStatement();
                     var target = sql.executeQuery("SELECT DATABASE(),@@server_uuid,VERSION(),CURRENT_USER()")) {
                    require(target.next() && schema.equals(target.getString(1))
                        && uuid.equals(target.getString(2)) && target.getString(3).startsWith("8.0.")
                        && (user + "@127.0.0.1").equals(target.getString(4)));
                }
                try (var sql = connection.createStatement(); var cipher = sql.executeQuery("SHOW SESSION STATUS LIKE 'Ssl_cipher'")) {
                    require(cipher.next() && !cipher.getString(2).isBlank());
                }
                accepted = true;
                return connection;
            } finally {
                if (!accepted) connection.close();
            }
        }
    }
}
