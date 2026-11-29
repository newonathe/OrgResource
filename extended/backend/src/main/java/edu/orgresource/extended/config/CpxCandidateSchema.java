package edu.orgresource.extended.config;

import java.sql.DriverManager;
import java.util.Map;
import java.util.UUID;
import java.util.regex.Pattern;

import org.flywaydb.core.Flyway;
import org.springframework.boot.flyway.autoconfigure.FlywayMigrationStrategy;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;

/** Candidate migrations are offline and restricted to identified fictional loopback databases. */
@Configuration(proxyBeanMethods = false)
@Profile("cpx-candidate")
public class CpxCandidateSchema {
    public static final String MIGRATE_ARGUMENT = "--migrate-cpx-candidate";
    private static final String[] LOCATIONS = {"classpath:db/migration", "classpath:db/cpx-migration"};
    private static final Pattern URL = Pattern.compile(
            "jdbc:mysql://127\\.0\\.0\\.1:([1-9][0-9]{0,4})/(orgresource_cpx_[a-f0-9]{12})");

    @Bean
    FlywayMigrationStrategy validateCandidateSchema() {
        return flyway -> {
            flyway.validate();
            if (flyway.info().current() == null || flyway.info().current().getVersion().getVersion().equals("7")
                    || flyway.info().pending().length != 0)
                throw new IllegalStateException("Prepare the isolated CPX candidate schema offline before startup.");
        };
    }

    public static void migrate(Map<String, String> env) throws Exception {
        String url = env.getOrDefault("CPX_MIGRATION_URL", "");
        var target = URL.matcher(url);
        if (!target.matches() || Integer.parseInt(target.group(1)) > 65535
                || !("MIGRATE FICTIONAL " + target.group(2)).equals(env.get("CPX_MIGRATION_CONFIRM")))
            throw new IllegalArgumentException("A confirmed fictional loopback CPX schema is required.");
        String expectedUuid = UUID.fromString(required(env, "CPX_MIGRATION_SERVER_UUID")).toString();
        String user = required(env, "CPX_MIGRATION_USER");
        String password = env.get("CPX_MIGRATION_PASSWORD");
        if (password == null) throw new IllegalArgumentException("The migration password setting is missing.");
        if (!identityMatches(url, user, password, target.group(2), expectedUuid))
            throw new IllegalArgumentException("The candidate MySQL identity did not match.");

        var flyway = Flyway.configure().locations(LOCATIONS).dataSource(url, user, password)
                .schemas(target.group(2)).createSchemas(false).cleanDisabled(true).load();
        var current = flyway.info().current();
        if (current == null || current.getVersion().compareTo(org.flywaydb.core.api.MigrationVersion.fromVersion("7")) < 0)
            throw new IllegalStateException("An existing V7 fictional schema is required.");
        flyway.migrate();
    }

    private static boolean identityMatches(String url, String user, String password, String schema, String uuid) throws Exception {
        try (var connection = DriverManager.getConnection(url, user, password);
             var statement = connection.createStatement();
             var rows = statement.executeQuery("SELECT DATABASE(), @@server_uuid, VERSION()")) {
            return rows.next() && schema.equals(rows.getString(1)) && uuid.equals(rows.getString(2))
                    && rows.getString(3).startsWith("8.0.");
        }
    }

    private static String required(Map<String, String> env, String key) {
        String value = env.get(key);
        if (value == null || value.isBlank()) throw new IllegalArgumentException("Required migration setting is missing.");
        return value;
    }
}
