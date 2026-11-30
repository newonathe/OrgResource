import { useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { api, request, type WorkspacePage } from "../api/client";
import { identityApi, newOperationIdentity, type GovernanceMember, type Role } from "../api/extended";
import type { Department, ResourceType } from "../api/types";
import { explainError } from "../domain";
import { Button, GlassPanel, Notice, PageHeader, PageNavigation, usePageCursors } from "../ui";
import { ResourceImportPanel } from "./ResourceImportPanel";
import { ForecastPanel } from "./StockOperationsPanels";
import { resourceLink } from "./ResourceLinkPage";

interface Affiliation { membershipId: string; departmentId: number | null; departmentName: string | null; version: number }
interface CatalogItem {
  id: string; name: string; type: ResourceType; departmentId: number | null; departmentName: string | null;
  category: string | null; unit: string | null; availability: "AVAILABLE" | "UNAVAILABLE"; archived: boolean;
}
interface Metadata {
  id: string; name: string; departmentId: number | null; unit: string | null; category: string | null;
  location: string | null; description: string | null; archived: boolean; version: number;
}
const orgPath = (org: string) => "/v2/orgs/" + encodeURIComponent(org);
const read = <T,>(path: string, signal: AbortSignal) =>
  request<T>(path, "GET", undefined, { signal }).then(result => result.data);
const update = <T,>(path: string, version: number, fields: object) => {
  const identity = newOperationIdentity();
  return request<T>(path, "POST", { ...fields, operationId: identity.operationId }, {
    headers: { "If-Match": '"v' + version + '"', "Idempotency-Key": identity.idempotencyKey },
  }).then(result => result.data);
};

export function CatalogPage({ orgId, role }: { orgId: string; role: Role }) {
  const manageStock = role === "OWNER" || role === "CUSTODIAN";
  const govern = role === "OWNER" || role === "ADMIN";
  const [department, setDepartment] = useState("");
  const [search, setSearch] = useState("");
  const [type, setType] = useState("");
  const [includeArchived, setIncludeArchived] = useState(false);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [affiliation, setAffiliation] = useState<Affiliation | null>(null);
  const [result, setResult] = useState<WorkspacePage<CatalogItem>>({ items: [], nextCursor: null });
  const [selected, setSelected] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [filterError, setFilterError] = useState("");
  const [reload, setReload] = useState(0);
  const { cursor, page, move } = usePageCursors(JSON.stringify([orgId, department, search, type, includeArchived]));

  useEffect(() => {
    const controller = new AbortController();
    void Promise.all([api.departments(controller.signal),
      read<Affiliation>(orgPath(orgId) + "/my-department", controller.signal)]).then(([rows, own]) => {
      if (!controller.signal.aborted) { setDepartments(rows); setAffiliation(own); setFilterError(""); }
    }).catch(reason => { if (!controller.signal.aborted) setFilterError(explainError(reason)); });
    return () => controller.abort();
  }, [orgId, reload]);

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({ limit: "25" });
    if (department) params.set("departmentId", department);
    if (search.trim()) params.set("search", search.trim());
    if (type) params.set("type", type);
    if (includeArchived) params.set("includeArchived", "true");
    if (cursor) params.set("cursor", cursor);
    void read<WorkspacePage<CatalogItem>>(orgPath(orgId) + "/catalog?" + params, controller.signal).then(data => {
      if (!controller.signal.aborted) { setResult(data); setError(""); setBusy(false); }
    }).catch(reason => {
      if (!controller.signal.aborted) {
        setError(explainError(reason)); setResult({ items: [], nextCursor: null }); setBusy(false);
      }
    });
    return () => controller.abort();
  }, [orgId, department, search, type, includeArchived, cursor, reload]);

  const restricted = role === "MEMBER" || role === "LEAD";
  const refresh = () => { setBusy(true); setReload(value => value + 1); };
  return <section className="page-shell">
    <PageHeader eyebrow="Organization" title="Resource catalog" description="Browse shared resources and stewardship by department." />
    <GlassPanel className="list-panel" tilt={false}>
      <h2>My department</h2>
      {filterError ? <Notice tone="danger" role="alert">{filterError}</Notice>
        : affiliation ? <p>{affiliation.departmentName ?? "No department is assigned to this membership."}</p>
          : <p role="status">Loading department…</p>}
      {restricted && affiliation?.departmentId === null && <p>Shared resources are available to browse.</p>}
      <div className="filter-row">
        <label>Search resources<input value={search} maxLength={100} onChange={event => { setBusy(true); setSearch(event.target.value); }} /></label>
        <label>Steward department<select value={department}
          disabled={restricted && !affiliation?.departmentId}
          onChange={event => { setBusy(true); setDepartment(event.target.value); }}>
          <option value="">All visible resources</option>
          {departments.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}
        </select></label>
        <label>Type<select value={type} onChange={event => { setBusy(true); setType(event.target.value); }}>
          <option value="">All types</option><option value="REUSABLE">Reusable</option><option value="CONSUMABLE">Consumable</option>
        </select></label>
        {manageStock && <label><input type="checkbox" checked={includeArchived}
          onChange={event => { setBusy(true); setIncludeArchived(event.target.checked); }} /> Include archived</label>}
      </div>
      {busy ? <p role="status">Loading resources…</p> : error ? <Notice tone="danger" role="alert">{error} <Button onClick={refresh}>Retry</Button></Notice>
        : result.items.length === 0 ? <p>No resources match these filters.</p> : <ul aria-label="Catalog resources">
          {result.items.map(row => <li key={row.id}>
            <strong>{row.archived ? row.name : <Link to={resourceLink(orgId, row.id)}>{row.name}</Link>}</strong> · {row.departmentName ?? "Shared"} · {row.type === "REUSABLE" ? "Reusable" : "Consumable"}
            {row.category && " · " + row.category}{row.unit && " · " + row.unit} · {row.archived ? "Archived" : row.availability === "AVAILABLE" ? "Currently available" : "Currently unavailable"}
            {manageStock && <Button onClick={() => setSelected(row.id)} aria-label={"Manage " + row.name}>Manage</Button>}
          </li>)}
        </ul>}
      <PageNavigation label="Catalog pages" page={page} count={result.items.length} hasNext={Boolean(result.nextCursor)} loading={busy}
        onPrevious={() => { setBusy(true); move("previous"); }}
        onNext={() => { if (result.nextCursor) { setBusy(true); move(result.nextCursor); } }} />
    </GlassPanel>
    {selected && manageStock && <MetadataPanel key={selected} path={orgPath(orgId) + "/resources/" + encodeURIComponent(selected)}
      departments={departments} onClose={() => setSelected(null)} onChange={refresh} />}
    {govern && <AffiliationPanel orgId={orgId} role={role} departments={departments} onChange={refresh} />}
    {manageStock && <ResourceImportPanel orgId={orgId} onComplete={refresh} />}
  </section>;
}

function MetadataPanel({ path, departments, onClose, onChange }: {
  path: string; departments: Department[]; onClose(): void; onChange(): void;
}) {
  const [data, setData] = useState<Metadata | null>(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const [image, setImage] = useState<File | null>(null);
  const [reload, setReload] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    void read<Metadata>(path + "/metadata", controller.signal).then(row => {
      if (!controller.signal.aborted) setData(row);
    }).catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [path, reload]);

  async function save(action: "metadata" | "archive" | "unarchive") {
    if (!data || busy) return;
    setBusy(true); setError(""); setStatus("");
    try {
      const fields = action === "metadata" ? {
        departmentId: data.departmentId, unit: data.unit, category: data.category, location: data.location, description: data.description,
      } : {};
      setData(await update<Metadata>(path + "/" + action, data.version, fields));
      setStatus(action === "metadata" ? "Resource details saved." : action === "archive" ? "Resource archived." : "Resource restored.");
      onChange();
    } catch (reason) {
      setError(explainError(reason));
    } finally { setBusy(false); }
  }

  async function uploadImage() {
    if (!data || !image || busy) return;
    setBusy(true); setError(""); setStatus("");
    const form = new FormData();
    form.append("file", image);
    try {
      const result = await request<{ version: number }>(path + "/image", "POST", form, {
        multipart: true, headers: { "If-Match": '"v' + data.version + '"' },
      });
      setData({ ...data, version: result.data.version });
      setImage(null);
      setStatus("Resource image saved.");
    } catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  return <GlassPanel className="list-panel" tilt={false}>
    <h2>{data ? "Manage " + data.name : "Manage resource"}</h2>
    {error && <Notice tone="danger" role="alert">{error} <Button onClick={() => { setData(null); setError(""); setReload(value => value + 1); }}>Reload resource</Button></Notice>}
    {status && <Notice tone="success" role="status">{status}</Notice>}
    {!data && !error && <p role="status">Loading resource…</p>}
    {data && <form onSubmit={event => { event.preventDefault(); void save("metadata"); }}>
      <fieldset disabled={busy || Boolean(error)} className="form-grid">
        <label>Steward department<select value={data.departmentId ?? ""} onChange={event => setData({ ...data, departmentId: event.target.value ? Number(event.target.value) : null })}>
          <option value="">Shared</option>
          {departments.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}
        </select></label>
        {(["unit", "category", "location", "description"] as const).map((key, index) =>
          <label key={key}>{key[0].toUpperCase() + key.slice(1)}<input maxLength={[32, 80, 120, 500][index]}
            value={data[key] ?? ""} onChange={event => setData({ ...data, [key]: event.target.value })} /></label>)}
        <Button type="submit" variant="primary">Save details</Button>
        <Button type="button" onClick={() => void save(data.archived ? "unarchive" : "archive")}>{data.archived ? "Restore resource" : "Archive resource"}</Button>
      </fieldset>
    </form>}
    {data && !data.archived && <><form className="form-grid" onSubmit={event => { event.preventDefault(); void uploadImage(); }}>
      <label>Resource image<input type="file" accept="image/png,image/jpeg" disabled={busy || Boolean(error)}
        onChange={event => setImage(event.target.files?.[0] ?? null)} /></label>
      <Button disabled={!image || busy || Boolean(error)}>Save image</Button>
    </form><ForecastPanel path={path} /></>}
    <Button onClick={onClose}>Close</Button>
  </GlassPanel>;
}

function AffiliationPanel({ orgId, role, departments, onChange }: {
  orgId: string; role: Role; departments: Department[]; onChange(): void;
}) {
  const [members, setMembers] = useState<GovernanceMember[]>([]);
  const [selected, setSelected] = useState("");
  const [member, setMember] = useState<Affiliation | null>(null);
  const [cursor, setCursor] = useState<string | null>(null);
  const [nextCursor, setNextCursor] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [reload, setReload] = useState(0);
  const path = orgPath(orgId) + "/members/" + encodeURIComponent(selected) + "/department";

  useEffect(() => {
    const controller = new AbortController();
    void identityApi.members(orgId, cursor ?? undefined, controller.signal).then(page => {
      if (controller.signal.aborted) return;
      const eligible = page.items.filter(row => row.status === "ACTIVE" && (role === "OWNER" || (row.role !== "OWNER" && row.role !== "ADMIN")));
      setMembers(rows => cursor ? [...rows, ...eligible.filter(item => !rows.some(row => row.id === item.id))] : eligible);
      setNextCursor(page.nextCursor);
    }).catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [orgId, role, cursor]);

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    void read<Affiliation>(path, controller.signal).then(row => {
      if (!controller.signal.aborted) setMember(row);
    }).catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [selected, path, reload]);

  async function save(event: FormEvent) {
    event.preventDefault();
    if (!member || member.membershipId !== selected || busy) return;
    setBusy(true); setStatus(""); setError("");
    try {
      setMember(await update<Affiliation>(path, member.version, { departmentId: member.departmentId }));
      setStatus("Department assignment saved.");
      onChange();
    } catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  return <GlassPanel className="list-panel" tilt={false}>
    <h2>Member department assignments</h2>
    {error && <Notice tone="danger" role="alert">{error}
      {selected && <Button onClick={() => { setMember(null); setError(""); setReload(value => value + 1); }}>Reload assignment</Button>}
    </Notice>}
    {status && <Notice tone="success" role="status">{status}</Notice>}
    <form onSubmit={event => void save(event)} className="form-grid">
      <label>Member<select value={selected} disabled={busy} onChange={event => { setMember(null); setSelected(event.target.value); setStatus(""); setError(""); }}>
        <option value="">Choose a member</option>
        {members.map(row => <option key={row.id} value={row.id}>{row.displayName} · {row.role}</option>)}
      </select></label>
      {member && <label>Primary department<select value={member.departmentId ?? ""} disabled={busy || Boolean(error)}
        onChange={event => setMember({ ...member, departmentId: event.target.value ? Number(event.target.value) : null })}>
        <option value="">Unassigned</option>
        {departments.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}
      </select></label>}
      <Button type="submit" variant="primary" disabled={!member || busy || Boolean(error)}>Save assignment</Button>
    </form>
    {nextCursor && <Button onClick={() => setCursor(nextCursor)}>Load more members</Button>}
  </GlassPanel>;
}
