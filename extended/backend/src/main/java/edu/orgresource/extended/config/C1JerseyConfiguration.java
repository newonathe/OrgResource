package edu.orgresource.extended.config;

import org.glassfish.jersey.jackson.JacksonFeature;
import org.glassfish.jersey.media.multipart.MultiPartFeature;
import org.glassfish.jersey.server.ResourceConfig;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;
import org.springframework.core.env.Profiles;

import edu.orgresource.extended.api.C1ApiExceptionMapper;
import edu.orgresource.extended.api.C1BadRequestExceptionMapper;
import edu.orgresource.extended.api.C1ClientErrorResponseFilter;
import edu.orgresource.extended.api.C1FallbackExceptionMapper;
import edu.orgresource.extended.api.C1IntegrityExceptionMapper;
import edu.orgresource.extended.api.C1JacksonInputExceptionMapper;
import edu.orgresource.extended.api.C1ParamExceptionMapper;
import edu.orgresource.extended.api.C1ValidationExceptionMapper;
import edu.orgresource.extended.rest.AllocationResource;
import edu.orgresource.extended.rest.C1AuthResource;
import edu.orgresource.extended.rest.C1GovernanceResource;
import edu.orgresource.extended.rest.C1InvitationResource;
import edu.orgresource.extended.rest.C1SessionResource;
import edu.orgresource.extended.rest.CpxCatalogResource;
import edu.orgresource.extended.rest.CpxForecastResource;
import edu.orgresource.extended.rest.CpxRequestResource;
import edu.orgresource.extended.rest.CpxReportsResource;
import edu.orgresource.extended.rest.CpxResourceImportResource;
import edu.orgresource.extended.rest.CpxSettlementResource;
import edu.orgresource.extended.rest.DepartmentResource;
import edu.orgresource.extended.rest.DemoMetadataResource;
import edu.orgresource.extended.rest.InventoryResource;
import edu.orgresource.extended.rest.ProjectResource;
import edu.orgresource.extended.rest.ProjectWorkResource;
import edu.orgresource.extended.rest.ReportingResource;
import edu.orgresource.extended.rest.ResourceRequirementResource;
import edu.orgresource.extended.rest.ResourceResource;
import edu.orgresource.extended.rest.V2DepartmentResource;
import edu.orgresource.extended.rest.WorkspacePageResource;

@Configuration
public class C1JerseyConfiguration {
    @Bean
    ResourceConfig runtimeResourceConfig(Environment environment) {
        ResourceConfig config = c1ResourceConfig();
        if (environment.acceptsProfiles(Profiles.of("cpx-candidate"))) {
            config.register(CpxCatalogResource.class);
            config.register(CpxForecastResource.class);
            config.register(CpxRequestResource.class);
            config.register(CpxReportsResource.class);
            config.register(CpxResourceImportResource.class);
            config.register(CpxSettlementResource.class);
        }
        return config;
    }

    ResourceConfig c1ResourceConfig() {
        ResourceConfig config = new ResourceConfig();
        config.register(DepartmentResource.class);
        config.register(DemoMetadataResource.class);
        config.register(ProjectResource.class);
        config.register(ProjectWorkResource.class);
        config.register(ResourceResource.class);
        config.register(ResourceRequirementResource.class);
        config.register(AllocationResource.class);
        config.register(V2DepartmentResource.class);
        config.register(WorkspacePageResource.class);
        config.register(C1AuthResource.class);
        config.register(C1SessionResource.class);
        config.register(C1GovernanceResource.class);
        config.register(C1InvitationResource.class);
        config.register(InventoryResource.class);
        config.register(ReportingResource.class);
        config.register(JacksonFeature.class);
        config.register(MultiPartFeature.class);
        config.register(C1ApiExceptionMapper.class);
        config.register(C1BadRequestExceptionMapper.class);
        config.register(C1IntegrityExceptionMapper.class);
        config.register(C1JacksonInputExceptionMapper.class);
        config.register(C1ParamExceptionMapper.class);
        config.register(C1ClientErrorResponseFilter.class);
        config.register(C1ValidationExceptionMapper.class);
        config.register(C1FallbackExceptionMapper.class);
        return config;
    }
}
