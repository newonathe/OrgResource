package edu.orgresource.extended.ops;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.regex.Pattern;
import java.util.zip.CRC32;

import org.springframework.core.io.Resource;
import org.springframework.core.io.support.PathMatchingResourcePatternResolver;

/** The versioned SQL inventory in the running artifact, without elevated Flyway access. */
final class CpxMigrationInventory {
    private static final String BASELINE = "classpath:db/migration";
    private static final String CANDIDATE = "classpath:db/cpx-migration";
    private static final Pattern VERSIONED_SQL = Pattern.compile("V([1-9][0-9]{0,3})__[a-zA-Z0-9_]+\\.sql");
    private static final int MAX_MIGRATIONS = 128;
    private static final int QUERY_TIMEOUT_SECONDS = 2;
    private final List<Migration> expected;

    private CpxMigrationInventory(List<Migration> expected) {
        this.expected = expected;
    }

    static CpxMigrationInventory load(String configuredLocations) throws IOException {
        String[] locations = configuredLocations.strip().split("\\s*,\\s*", -1);
        boolean candidate = locations.length == 2 && BASELINE.equals(locations[0]) && CANDIDATE.equals(locations[1]);
        if (!candidate && !(locations.length == 1 && BASELINE.equals(locations[0])))
            throw new IOException("Unsupported packaged migration locations");
        var resolver = new PathMatchingResourcePatternResolver();
        var baseline = resolver.getResources("classpath*:db/migration/*.sql");
        var additions = candidate ? resolver.getResources("classpath*:db/cpx-migration/*.sql") : new Resource[0];
        if (baseline.length != 7 || candidate && additions.length == 0
                || baseline.length + additions.length > MAX_MIGRATIONS)
            throw new IOException("Unsupported packaged migration inventory");
        List<Migration> migrations = new ArrayList<>(baseline.length + additions.length);
        collect(baseline, 1, 7, migrations);
        collect(additions, 8, MAX_MIGRATIONS, migrations);
        migrations.sort(Comparator.comparingInt(Migration::version));
        for (int i = 0; i < migrations.size(); i++) {
            if (migrations.get(i).version() != i + 1)
                throw new IOException("Missing or duplicate packaged migration");
        }
        return new CpxMigrationInventory(List.copyOf(migrations));
    }

    private static void collect(Resource[] resources, int min, int max, List<Migration> migrations) throws IOException {
        for (Resource resource : resources) {
            String filename = resource.getFilename();
            var name = VERSIONED_SQL.matcher(filename == null ? "" : filename);
            if (!name.matches()) throw new IOException("Unsupported packaged migration name");
            int version = Integer.parseInt(name.group(1));
            if (version < min || version > max)
                throw new IOException("Unsupported packaged migration version");
            migrations.add(new Migration(version, filename, checksum(resource)));
        }
    }

    boolean matches(Connection connection) throws SQLException {
        try (var query = connection.prepareStatement("""
                SELECT installed_rank, version, type, script, checksum, success
                FROM flyway_schema_history ORDER BY installed_rank LIMIT ?
                """)) {
            query.setQueryTimeout(QUERY_TIMEOUT_SECONDS);
            query.setInt(1, expected.size() + 1);
            try (var rows = query.executeQuery()) {
                for (Migration migration : expected) {
                    if (!rows.next()
                            || rows.getInt(1) != migration.version()
                            || !Integer.toString(migration.version()).equals(rows.getString(2))
                            || !"SQL".equals(rows.getString(3))
                            || !migration.script().equals(rows.getString(4))
                            || !Integer.valueOf(migration.checksum()).equals(rows.getObject(5, Integer.class))
                            || !rows.getBoolean(6))
                        return false;
                }
                return !rows.next();
            }
        }
    }

    // Versioned Flyway SQL checksums are CRC32 over UTF-8 lines without line
    // separators or an initial BOM. The real MySQL test compares Flyway's records.
    private static int checksum(Resource resource) throws IOException {
        var crc = new CRC32();
        try (var reader = new BufferedReader(
                new InputStreamReader(resource.getInputStream(), StandardCharsets.UTF_8))) {
            String line = reader.readLine();
            if (line != null && line.startsWith("\ufeff")) line = line.substring(1);
            while (line != null) {
                crc.update(line.getBytes(StandardCharsets.UTF_8));
                line = reader.readLine();
            }
        }
        return (int) crc.getValue();
    }

    private record Migration(int version, String script, int checksum) { }
}
