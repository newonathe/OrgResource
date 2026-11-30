package edu.orgresource.extended.service;

import org.springframework.core.env.Environment;
import org.springframework.core.env.Profiles;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.identity.Membership.Role;
import edu.orgresource.extended.security.C1OrganizationContext;

@Component
public class CpxCatalogPolicy {
    private final boolean enabled;
    private final JdbcTemplate jdbc;
    private final C1OrganizationContext context;

    CpxCatalogPolicy(Environment environment, JdbcTemplate jdbc, C1OrganizationContext context) {
        this.enabled = environment.acceptsProfiles(Profiles.of("cpx-candidate"));
        this.jdbc = jdbc;
        this.context = context;
    }

    public boolean enabled() { return enabled; }

    void requireEnabled() {
        if (!enabled) throw new C1ApiException(404, "NOT_FOUND", "The requested resource was not found.");
    }

    void requireRichRead(long org) {
        if (enabled) context.requireCurrentReadRole(org, Role.OWNER, Role.ADMIN, Role.CUSTODIAN);
    }

    void requireSelected(long org) {
        if (context.currentOrganizationId() != org)
            throw new C1ApiException(404, "NOT_FOUND", "The requested record was not found in this workspace.");
    }

    void requireActiveResource(long org, long id) {
        if (enabled && archived(org, id))
            throw new C1ApiException(409, "RESOURCE_ARCHIVED", "Restore this resource before using it for new work.");
    }

    boolean archived(long org, long id) {
        return Boolean.TRUE.equals(jdbc.queryForObject(
                "SELECT archived_at IS NOT NULL FROM resource WHERE organization_id=? AND id=?", Boolean.class, org, id));
    }
}
