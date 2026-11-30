package edu.orgresource.extended.ops;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.session.web.http.SessionRepositoryFilter;

import jakarta.servlet.DispatcherType;
import jakarta.servlet.Filter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

@Configuration(proxyBeanMethods = false)
@ConditionalOnWebApplication(type = ConditionalOnWebApplication.Type.SERVLET)
@ConditionalOnProperty(name = "c1.ops.health.enabled", havingValue = "true")
public class CpxProbeConfiguration {
    private static final String LIVE = "/internal/health/live";
    private static final String READY = "/internal/health/ready";

    @Bean
    FilterRegistrationBean<Filter> cpxStatusProbes(CpxReadinessMonitor readiness) {
        Filter filter = (servletRequest, servletResponse, chain) -> {
            HttpServletRequest request = (HttpServletRequest) servletRequest;
            HttpServletResponse response = (HttpServletResponse) servletResponse;
            String uri = request.getRequestURI();
            boolean live = uri.equals(request.getContextPath() + LIVE);
            boolean ready = uri.equals(request.getContextPath() + READY);
            if ((!live && !ready) || (!"GET".equals(request.getMethod()) && !"HEAD".equals(request.getMethod()))) {
                chain.doFilter(request, response);
                return;
            }
            // An expired application cookie must never make liveness query the session database.
            response.setHeader("Cache-Control", "no-store");
            response.setHeader("X-Content-Type-Options", "nosniff");
            response.setStatus(live || readiness.isReady() ? 200 : 503);
            response.setContentLength(0);
        };
        var registration = new FilterRegistrationBean<>(filter);
        registration.setDispatcherTypes(DispatcherType.REQUEST);
        registration.addUrlPatterns(LIVE, READY);
        registration.setOrder(SessionRepositoryFilter.DEFAULT_ORDER - 1);
        return registration;
    }
}
