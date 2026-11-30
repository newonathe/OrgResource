package edu.orgresource.extended.rest;

import java.util.UUID;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.identity.C1HttpResponses;
import edu.orgresource.extended.service.CpxRequestService;
import edu.orgresource.extended.service.CpxRequestService.CancelRequest;
import edu.orgresource.extended.service.CpxRequestService.CreateRequest;
import edu.orgresource.extended.service.CpxRequestService.EntitlementChange;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.DefaultValue;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.HeaderParam;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;

@Component
@Path("/v2/orgs/{organizationId}")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class CpxRequestResource {
    @Autowired private CpxRequestService requests;

    @GET @Path("/requestable-projects")
    public Response projects(@PathParam("organizationId") UUID org, @DefaultValue("50") @QueryParam("limit") int limit,
            @QueryParam("cursor") String cursor, @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, requests.requestableProjects(org, limit, cursor), request, true);
    }

    @GET @Path("/requestable-requirements")
    public Response requirements(@PathParam("organizationId") UUID org, @QueryParam("projectId") UUID project,
            @DefaultValue("50") @QueryParam("limit") int limit, @QueryParam("cursor") String cursor,
            @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, requests.requestableRequirements(org, project, limit, cursor), request, true);
    }

    @GET @Path("/my-requests")
    public Response ownRequests(@PathParam("organizationId") UUID org, @DefaultValue("50") @QueryParam("limit") int limit,
            @QueryParam("cursor") String cursor, @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, requests.myRequests(org, limit, cursor), request, true);
    }

    @GET @Path("/inbox")
    public Response inbox(@PathParam("organizationId") UUID org, @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, requests.inbox(org), request, true);
    }

    @GET @Path("/projects/{projectId}/request-membership")
    public Response entitlement(@PathParam("organizationId") UUID org, @PathParam("projectId") UUID project,
            @QueryParam("membershipId") UUID member, @Context HttpServletRequest request) {
        var view = requests.entitlement(org, project, member);
        return CpxCatalogResource.versioned(view, view.version(), request);
    }

    @POST @Path("/projects/{projectId}/request-membership")
    public Response changeEntitlement(@PathParam("organizationId") UUID org, @PathParam("projectId") UUID project,
            EntitlementChange body, @HeaderParam("If-Match") String version, @HeaderParam("Idempotency-Key") String key,
            @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return CpxCatalogResource.operation(requests.changeEntitlement(org, project, body, version, key, requestId), requestId);
    }

    @POST @Path("/self-requests")
    public Response create(@PathParam("organizationId") UUID org, CreateRequest body,
            @HeaderParam("Idempotency-Key") String key, @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return CpxCatalogResource.operation(requests.create(org, body, key, requestId), requestId);
    }

    @POST @Path("/self-requests/{requestId}/cancel")
    public Response cancel(@PathParam("organizationId") UUID org, @PathParam("requestId") UUID id, CancelRequest body,
            @HeaderParam("If-Match") String version, @HeaderParam("Idempotency-Key") String key,
            @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return CpxCatalogResource.operation(requests.cancel(org, id, body == null ? null : body.operationId(),
                version, key, requestId), requestId);
    }
}
