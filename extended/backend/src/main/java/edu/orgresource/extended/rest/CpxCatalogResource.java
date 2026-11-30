package edu.orgresource.extended.rest;

import java.io.IOException;
import java.io.InputStream;
import java.util.UUID;

import org.glassfish.jersey.media.multipart.FormDataBodyPart;
import org.glassfish.jersey.media.multipart.FormDataParam;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.domain.ResourceType;
import edu.orgresource.extended.api.C1ApiException;
import edu.orgresource.extended.identity.C1HttpResponses;
import edu.orgresource.extended.service.CpxCatalogService;
import edu.orgresource.extended.service.CpxCatalogService.DepartmentChange;
import edu.orgresource.extended.service.CpxCatalogService.LifecycleChange;
import edu.orgresource.extended.service.CpxCatalogService.MetadataChange;
import edu.orgresource.extended.service.InventoryService;
import edu.orgresource.extended.service.ResourceImageSupport;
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
public class CpxCatalogResource {
    @Autowired private CpxCatalogService catalog;

    @GET @Path("/catalog")
    public Response catalog(@PathParam("organizationId") UUID org, @QueryParam("departmentId") Long department,
            @QueryParam("search") String search, @QueryParam("type") ResourceType type,
            @QueryParam("includeArchived") boolean includeArchived, @DefaultValue("50") @QueryParam("limit") int limit,
            @QueryParam("cursor") String cursor, @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, catalog.catalog(org, department, search, type, includeArchived, limit, cursor), request, true);
    }

    @GET @Path("/catalog/{resourceId}")
    public Response detail(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, catalog.detail(org, resource), request, true);
    }

    @GET @Path("/catalog/{resourceId}/image") @Produces({"image/png", "image/jpeg"})
    public Response image(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource) {
        var image = catalog.image(org, resource);
        return Response.ok(image.bytes(), image.contentType()).header("Cache-Control", "no-store")
                .header("X-Content-Type-Options", "nosniff").build();
    }

    @POST @Path("/resources/{resourceId}/image") @Consumes(MediaType.MULTIPART_FORM_DATA)
    public Response uploadImage(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            @HeaderParam("If-Match") String version, @FormDataParam("file") FormDataBodyPart file,
            @Context HttpServletRequest request) {
        if (file == null) throw new C1ApiException(400, "INVALID_IMAGE", "Include a PNG or JPEG file.");
        try (InputStream input = file.getValueAs(InputStream.class)) {
            if (input == null) throw new C1ApiException(400, "INVALID_IMAGE", "Include a PNG or JPEG file.");
            var result = catalog.uploadImage(org, resource, ResourceImageSupport.readBounded(input), file.getMediaType().toString(), version);
            return versioned(result, result.version(), request);
        } catch (IOException failed) {
            throw new C1ApiException(400, "INVALID_IMAGE", "The image upload could not be read.");
        }
    }

    @GET @Path("/my-department")
    public Response myDepartment(@PathParam("organizationId") UUID org, @Context HttpServletRequest request) {
        var view = catalog.myDepartment(org);
        return versioned(view, view.version(), request);
    }

    @GET @Path("/members/{membershipId}/department")
    public Response memberDepartment(@PathParam("organizationId") UUID org, @PathParam("membershipId") UUID member,
            @Context HttpServletRequest request) {
        var view = catalog.memberDepartment(org, member);
        return versioned(view, view.version(), request);
    }

    @POST @Path("/members/{membershipId}/department")
    public Response updateDepartment(@PathParam("organizationId") UUID org, @PathParam("membershipId") UUID member,
            DepartmentChange body, @HeaderParam("Idempotency-Key") String key, @HeaderParam("If-Match") String version,
            @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return operation(catalog.updateDepartment(org, member, body, key, version, requestId), requestId);
    }

    @GET @Path("/resources/{resourceId}/metadata")
    public Response metadata(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            @Context HttpServletRequest request) {
        var view = catalog.metadata(org, resource);
        return versioned(view, view.version(), request);
    }

    @POST @Path("/resources/{resourceId}/metadata")
    public Response updateMetadata(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            MetadataChange body, @HeaderParam("Idempotency-Key") String key, @HeaderParam("If-Match") String version,
            @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return operation(catalog.updateMetadata(org, resource, body, key, version, requestId), requestId);
    }

    @POST @Path("/resources/{resourceId}/archive")
    public Response archive(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            LifecycleChange body, @HeaderParam("Idempotency-Key") String key, @HeaderParam("If-Match") String version,
            @Context HttpServletRequest request) {
        return lifecycle(org, resource, body, true, key, version, request);
    }

    @POST @Path("/resources/{resourceId}/unarchive")
    public Response restore(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            LifecycleChange body, @HeaderParam("Idempotency-Key") String key, @HeaderParam("If-Match") String version,
            @Context HttpServletRequest request) {
        return lifecycle(org, resource, body, false, key, version, request);
    }

    private Response lifecycle(UUID org, UUID resource, LifecycleChange body, boolean archive, String key, String version,
            HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return operation(catalog.setArchive(org, resource, archive, body == null ? null : body.operationId(), key, version, requestId), requestId);
    }

    static Response versioned(Object view, long version, HttpServletRequest request) {
        return Response.fromResponse(C1HttpResponses.envelope(200, view, request, true))
                .header("ETag", InventoryService.etag(version)).build();
    }

    static Response operation(InventoryService.OperationResponse result, String requestId) {
        var response = Response.status(result.status()).type(MediaType.APPLICATION_JSON_TYPE).entity(result.json())
                .header("X-Request-ID", requestId).header("Cache-Control", "no-store");
        if (result.etag() != null) response.header("ETag", result.etag());
        return response.build();
    }
}
