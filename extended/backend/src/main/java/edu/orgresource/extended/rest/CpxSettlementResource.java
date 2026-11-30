package edu.orgresource.extended.rest;

import java.util.UUID;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.identity.C1HttpResponses;
import edu.orgresource.extended.service.CpxSettlementService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.HeaderParam;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;

@Component
@Path("/v2/orgs/{organizationId}/allocations/{allocationId}/settlements")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class CpxSettlementResource {
    @Autowired private CpxSettlementService settlements;

    @GET
    public Response custody(@PathParam("organizationId") UUID org, @PathParam("allocationId") UUID allocation,
            @Context HttpServletRequest request) {
        var view = settlements.summary(org, allocation);
        return CpxCatalogResource.versioned(view, view.version(), request);
    }

    @POST
    public Response settle(@PathParam("organizationId") UUID org, @PathParam("allocationId") UUID allocation,
            CpxSettlementService.Request body, @HeaderParam("Idempotency-Key") String key,
            @HeaderParam("If-Match") String version, @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return CpxCatalogResource.operation(settlements.settle(org, allocation, body, key, version, requestId), requestId);
    }
}
