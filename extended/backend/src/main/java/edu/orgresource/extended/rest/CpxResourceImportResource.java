package edu.orgresource.extended.rest;

import java.io.InputStream;
import java.util.UUID;

import org.glassfish.jersey.media.multipart.FormDataParam;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.identity.C1HttpResponses;
import edu.orgresource.extended.service.CpxResourceImportService;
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
@Path("/v2/orgs/{organizationId}/resource-imports")
@Produces(MediaType.APPLICATION_JSON)
public class CpxResourceImportResource {
    @Autowired private CpxResourceImportService imports;

    @POST @Path("/preview") @Consumes(MediaType.MULTIPART_FORM_DATA)
    public Response preview(@PathParam("organizationId") UUID org, @FormDataParam("file") InputStream file,
            @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, imports.preview(org, file), request, true);
    }

    @POST @Consumes(MediaType.MULTIPART_FORM_DATA)
    public Response commit(@PathParam("organizationId") UUID org, @FormDataParam("file") InputStream file,
            @FormDataParam("operationId") UUID operation, @FormDataParam("previewDigest") String digest,
            @HeaderParam("Idempotency-Key") String key, @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return CpxCatalogResource.operation(imports.commit(org, file, operation, digest, key, requestId), requestId);
    }

    @GET @Path("/{operationId}")
    public Response receipt(@PathParam("organizationId") UUID org, @PathParam("operationId") UUID operation,
            @Context HttpServletRequest request) {
        String requestId = C1HttpResponses.requestId(request);
        return CpxCatalogResource.operation(imports.readReceipt(org, operation, requestId), requestId);
    }
}
