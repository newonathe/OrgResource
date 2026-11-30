package edu.orgresource.extended.rest;

import java.io.InputStream;
import java.util.Locale;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import edu.orgresource.extended.service.CpxReportsService;
import edu.orgresource.extended.service.ReportingComponent;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;

@Component
@Path("/v2/orgs/{organizationId}/reports/export")
@Consumes(MediaType.APPLICATION_JSON)
@Produces({MediaType.APPLICATION_JSON, "text/csv"})
public class CpxReportsResource {
    @Autowired private CpxReportsService reports;

    @POST
    public Response export(@PathParam("organizationId") UUID org, InputStream input) {
        var report = reports.export(org, input);
        boolean csv = report.format() == ReportingComponent.Format.CSV;
        String name = report.dataset().name().toLowerCase(Locale.ROOT).replace('_', '-');
        var response = Response.ok(report.bytes(), csv ? "text/csv; charset=utf-8" : MediaType.APPLICATION_JSON)
                .header("Content-Disposition", "attachment; filename=\"orgresource-" + name + (csv ? ".csv" : ".json") + "\"")
                .header("Cache-Control", "no-store").header("X-Content-Type-Options", "nosniff");
        if (report.nextCursor() != null) response.header("X-Next-Cursor", report.nextCursor());
        return response.build();
    }
}
