import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import qrcode from "qrcode-generator";
import { request } from "../api/client";
import { explainError } from "../domain";
import { GlassPanel, Notice, PageHeader } from "../ui";

const UUID_TEXT = "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}";
const uuid = new RegExp("^" + UUID_TEXT + "$", "i");
const linkPath = new RegExp("^/resource/" + UUID_TEXT + "/" + UUID_TEXT + "$", "i");
export const isResourceLink = (path: string) => linkPath.test(path);
export function resourceLink(org: string, resource: string) {
  if (!uuid.test(org) || !uuid.test(resource)) throw new Error("Invalid resource link.");
  return "/resource/" + org.toLowerCase() + "/" + resource.toLowerCase();
}

interface Detail {
  id: string; name: string; type: string; departmentName: string | null;
  category: string | null; unit: string | null; availability: string; imageAvailable: boolean;
}

export function ResourceLinkPage({ activeOrg }: { activeOrg: string }) {
  const { organizationId, resourceId } = useParams();
  const org = organizationId?.toLowerCase() ?? "";
  const resource = resourceId?.toLowerCase() ?? "";
  const identifiersValid = uuid.test(org) && uuid.test(resource);
  const active = identifiersValid && org === activeOrg.toLowerCase();
  const apiPath = active ? "/api/v2/orgs/" + org + "/catalog/" + resource : null;
  const [result, setResult] = useState<{ path: string; data: Detail } | { path: string; error: string } | null>(null);
  useEffect(() => {
    if (!apiPath) return;
    const controller = new AbortController();
    void request<Detail>(apiPath, "GET", undefined, { signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setResult({ path: apiPath, data }); })
      .catch(reason => { if (!controller.signal.aborted) setResult({ path: apiPath, error: explainError(reason) }); });
    return () => controller.abort();
  }, [apiPath]);
  const resolved = result?.path === apiPath ? result : null;

  return <section className="page-shell">
    <PageHeader eyebrow="Resource catalog" title="Resource details" description="Find the resource in your selected organization." />
    {!identifiersValid ? <Notice tone="danger">This resource link is invalid.</Notice>
      : !active ? <Notice tone="warning">Select the organization for this link using the organization switcher.</Notice>
        : !resolved ? <p role="status">Loading resource…</p>
          : "error" in resolved ? <Notice tone="danger">{resolved.error}</Notice>
            : <ResourceDetail item={resolved.data} org={org} imagePath={apiPath + "/image"} />}
    <p><Link to="/catalog">Back to catalog</Link></p>
  </section>;
}

function ResourceDetail({ item, org, imagePath }: { item: Detail; org: string; imagePath: string }) {
  const address = window.location.origin + "/#" + resourceLink(org, item.id);
  const code = qrcode(0, "M");
  code.addData(address);
  code.make();
  return <GlassPanel className="list-panel" tilt={false}>
    <h2>{item.name}</h2>
    <p>{item.departmentName ?? "Shared"} · {item.type === "REUSABLE" ? "Reusable" : "Consumable"}</p>
    {(item.category || item.unit) && <p>{[item.category, item.unit].filter(Boolean).join(" · ")}</p>}
    <p>{item.availability === "AVAILABLE" ? "Currently available" : "Currently unavailable"}</p>
    {item.imageAvailable && <img src={imagePath} alt={"Image of " + item.name} width={180} />}
    <h3>Share resource link</h3>
    <p>Recipients sign in and select the matching organization to view this resource.</p>
    <img src={code.createDataURL(4, 16)} alt="QR code for the resource link shown below" width={200} height={200} />
    <label>Resource URL<input readOnly value={address} onFocus={event => event.currentTarget.select()} /></label>
    <p><a href={address}>Open this resource by link</a></p>
  </GlassPanel>;
}
