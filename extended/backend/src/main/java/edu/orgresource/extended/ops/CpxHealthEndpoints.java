package edu.orgresource.extended.ops;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.core.annotation.Order;
import org.springframework.http.CacheControl;
import org.springframework.http.ResponseEntity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.context.NullSecurityContextRepository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import edu.orgresource.extended.security.C1RequestPaths;
import jakarta.servlet.http.HttpServletRequest;

/** Optional status-only HTTP probes intended for a private runtime or orchestrator. */
@RestController
@ConditionalOnWebApplication(type = ConditionalOnWebApplication.Type.SERVLET)
@ConditionalOnProperty(name = "c1.ops.health.enabled", havingValue = "true")
public class CpxHealthEndpoints {
    private static final String LIVE = "/internal/health/live";
    private static final String READY = "/internal/health/ready";
    private final CpxReadinessMonitor readiness;

    public CpxHealthEndpoints(CpxReadinessMonitor readiness) {
        this.readiness = readiness;
    }

    @Bean
    @Order(1)
    SecurityFilterChain cpxProbeSecurity(HttpSecurity http) throws Exception {
        http.securityMatcher(CpxHealthEndpoints::isProbePath)
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers(request -> "GET".equals(request.getMethod())
                                || "HEAD".equals(request.getMethod())).permitAll()
                        .anyRequest().denyAll())
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .securityContext(context -> context.securityContextRepository(new NullSecurityContextRepository()))
                .csrf(csrf -> csrf.disable())
                .requestCache(cache -> cache.disable())
                .logout(logout -> logout.disable());
        return http.build();
    }

    private static boolean isProbePath(HttpServletRequest request) {
        String path = C1RequestPaths.path(request);
        return LIVE.equals(path) || READY.equals(path);
    }

    @GetMapping(LIVE)
    ResponseEntity<Void> live() {
        return status(true);
    }

    @GetMapping(READY)
    ResponseEntity<Void> ready() {
        return status(readiness.isReady());
    }

    private static ResponseEntity<Void> status(boolean available) {
        return ResponseEntity.status(available ? 200 : 503).cacheControl(CacheControl.noStore()).build();
    }
}
