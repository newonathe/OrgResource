package edu.orgresource.extended.rest;

import java.util.UUID;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.identity.C1HttpResponses;
import edu.orgresource.extended.service.CpxForecastService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;

@Component
@Path("/v2/orgs/{organizationId}/resources/{resourceId}/reservation-forecast")
@Produces(MediaType.APPLICATION_JSON)
public class CpxForecastResource {
    @Autowired private CpxForecastService forecast;

    @GET
    public Response forecast(@PathParam("organizationId") UUID org, @PathParam("resourceId") UUID resource,
            @QueryParam("startAt") String start, @QueryParam("endAt") String end, @Context HttpServletRequest request) {
        return C1HttpResponses.envelope(200, forecast.forecast(org, resource, start, end), request, true);
    }
}
