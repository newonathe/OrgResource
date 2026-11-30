package edu.orgresource.extended.config;

import static org.junit.jupiter.api.Assertions.*;
import java.lang.annotation.Annotation;
import java.lang.reflect.Method;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import jakarta.ws.rs.HttpMethod;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import org.glassfish.jersey.server.ResourceConfig;
import org.junit.jupiter.api.Test;
import org.springframework.mock.env.MockEnvironment;
import edu.orgresource.extended.rest.*;

class C8JerseyRegistrationTest {
    // Independent executable check of Jersey registration; the JSON inventory is
    // checked against source separately by scripts/verify-c8-routes.mjs.
    private static final Map<Class<?>, Integer> EXPECTED = Map.ofEntries(
        Map.entry(AllocationResource.class, 9),
        Map.entry(C1AuthResource.class, 4),
        Map.entry(C1GovernanceResource.class, 10),
        Map.entry(C1InvitationResource.class, 1),
        Map.entry(C1SessionResource.class, 7),
        Map.entry(DemoMetadataResource.class, 1),
        Map.entry(DepartmentResource.class, 4),
        Map.entry(InventoryResource.class, 24),
        Map.entry(ProjectResource.class, 4),
        Map.entry(ProjectWorkResource.class, 8),
        Map.entry(ReportingResource.class, 3),
        Map.entry(ResourceRequirementResource.class, 4),
        Map.entry(ResourceResource.class, 7),
        Map.entry(V2DepartmentResource.class, 3),
        Map.entry(WorkspacePageResource.class, 6)
    );

    @Test
    void baseProfileRegistersLegacyAndGovernanceOperations() {
        assertRoutes(new C1JerseyConfiguration().c1ResourceConfig(), EXPECTED, 95);
    }

    @Test
    void candidateProfileRegistersTheAdditionalCatalogAndRequestOperations() {
        var environment = new MockEnvironment();
        environment.setActiveProfiles("cpx-candidate");
        var expected = new java.util.HashMap<>(EXPECTED);
        expected.put(CpxCatalogResource.class, 11);
        expected.put(CpxRequestResource.class, 8);
        expected.put(CpxResourceImportResource.class, 3);
        expected.put(CpxReportsResource.class, 1);
        expected.put(CpxForecastResource.class, 1);
        expected.put(CpxSettlementResource.class, 2);
        assertRoutes(new C1JerseyConfiguration().runtimeResourceConfig(environment), expected, 121);
    }

    private static void assertRoutes(ResourceConfig config, Map<Class<?>, Integer> expectedClasses, int expectedRoutes) {
        Set<Class<?>> registeredResources = new HashSet<>();
        for (Class<?> type : config.getClasses()) {
            if (type.getPackageName().equals("edu.orgresource.extended.rest")
                    && type.isAnnotationPresent(Path.class)) {
                registeredResources.add(type);
            }
        }
        assertEquals(expectedClasses.keySet(), registeredResources, "Missing or unexpected Jersey resource");

        Set<String> keys = new HashSet<>();
        int count = 0;
        for (Map.Entry<Class<?>, Integer> expected : expectedClasses.entrySet()) {
            Class<?> type = expected.getKey();
            Path root = type.getAnnotation(Path.class);
            assertNotNull(root, "Missing resource @Path: " + type.getSimpleName());
            int perClass = 0;
            for (Method method : type.getDeclaredMethods()) {
                String verb = null;
                for (Annotation annotation : method.getAnnotations()) {
                    HttpMethod http = annotation.annotationType().getAnnotation(HttpMethod.class);
                    if (http == null) continue;
                    assertNull(verb, "Multiple HTTP verbs on " + type.getSimpleName() + "." + method.getName());
                    verb = http.value();
                }
                if (verb == null) continue;
                // Jersey allows @Produces on the class or an individual method.
                // ReportingResource intentionally negotiates JSON and CSV per handler.
                Produces produces = method.getAnnotation(Produces.class);
                if (produces == null) produces = type.getAnnotation(Produces.class);
                assertNotNull(produces, "Missing response media type: " + type.getSimpleName() + "." + method.getName());
                Path suffix = method.getAnnotation(Path.class);
                String fullPath = "/api" + root.value() + (suffix == null ? "" : suffix.value());
                Set<String> mediaTypes = Set.of(produces.value());
                if ("GET".equals(verb) && fullPath.endsWith("/image")) {
                    assertEquals(Set.of("image/png", "image/jpeg"), mediaTypes, "Image endpoint must return image bytes");
                } else {
                    assertTrue(mediaTypes.contains(MediaType.APPLICATION_JSON),
                            "Expected JSON-compatible response contract: " + type.getSimpleName() + "." + method.getName());
                }
                assertTrue(keys.add(verb + " " + fullPath), "Duplicate HTTP route: " + verb + " " + fullPath);
                perClass++;
            }
            assertEquals(expected.getValue(), perClass, "Route count drift in " + type.getSimpleName());
            count += perClass;
        }
        assertEquals(expectedRoutes, count);
    }
}
