import { useEffect, useState, type FormEvent } from "react";
import { request, type WorkspacePage } from "../api/client";
import { newOperationIdentity, type Role } from "../api/extended";
import { projectWorkApi, type MembershipOption, type ProjectWork } from "../api/project-work";
import { explainError, formatManila } from "../domain";
import { Button, GlassPanel, Notice, PageHeader, PageNavigation, usePageCursors } from "../ui";

interface ProjectChoice { id: string; name: string; endAt: string }
interface RequirementChoice { id: string; resourceName: string; resourceType: string; quantity: number }
interface SelfRequest {
  id: string; projectName: string; resourceName: string; quantity: number; status: string;
  createdAt: string; version: number;
}
interface Entitlement { projectId: string; membershipId: string; granted: boolean; version: number }

const path = (orgId: string) => "/v2/orgs/" + encodeURIComponent(orgId);
function get<T>(url: string, signal: AbortSignal) {
  return request<T>(url, "GET", undefined, { signal }).then(result => result.data);
}
function page<T>(url: string, signal: AbortSignal, cursor: string | null = null) {
  const joiner = url.includes("?") ? "&" : "?";
  return get<WorkspacePage<T>>(url + joiner + "limit=25" + (cursor ? "&cursor=" + encodeURIComponent(cursor) : ""), signal);
}
function post<T>(url: string, body: object, version?: number) {
  const operation = newOperationIdentity();
  const headers: Record<string, string> = { "Idempotency-Key": operation.idempotencyKey };
  if (version !== undefined) headers["If-Match"] = '"v' + version + '"';
  return request<T>(url, "POST", { ...body, operationId: operation.operationId }, { headers }).then(result => result.data);
}

export function ResourceRequestsPage({ orgId, role }: { orgId: string; role: Role }) {
  const [items, setItems] = useState<WorkspacePage<SelfRequest>>({ items: [], nextCursor: null });
  const [projects, setProjects] = useState<WorkspacePage<ProjectChoice>>({ items: [], nextCursor: null });
  const [requirements, setRequirements] = useState<WorkspacePage<RequirementChoice>>({ items: [], nextCursor: null });
  const [selectedProject, setProject] = useState("");
  const [selectedRequirement, setRequirement] = useState("");
  const [quantity, setQuantity] = useState("");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [reload, setReload] = useState(0);
  const ownPages = usePageCursors(orgId + ":requests");
  const projectPages = usePageCursors(orgId + ":requestable-projects");
  const requirementPages = usePageCursors(orgId + ":" + selectedProject);
  const base = path(orgId);
  const selected = requirements.items.find(row => row.id === selectedRequirement);
  const canManage = role === "OWNER" || role === "ADMIN" || role === "LEAD";

  useEffect(() => {
    const controller = new AbortController();
    void page<SelfRequest>(base + "/my-requests", controller.signal, ownPages.cursor).then(data => {
      if (!controller.signal.aborted) { setItems(data); setLoading(false); }
    }).catch(reason => { if (!controller.signal.aborted) { setError(explainError(reason)); setLoading(false); } });
    return () => controller.abort();
  }, [base, ownPages.cursor, reload]);

  useEffect(() => {
    const controller = new AbortController();
    void page<ProjectChoice>(base + "/requestable-projects", controller.signal, projectPages.cursor)
      .then(data => { if (!controller.signal.aborted) setProjects(data); })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [base, projectPages.cursor, reload]);

  useEffect(() => {
    if (!selectedProject) return;
    const controller = new AbortController();
    void page<RequirementChoice>(base + "/requestable-requirements?projectId=" + encodeURIComponent(selectedProject),
      controller.signal, requirementPages.cursor).then(data => { if (!controller.signal.aborted) setRequirements(data); })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [base, selectedProject, requirementPages.cursor, reload]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const count = Number(quantity);
    if (!selected || !Number.isInteger(count) || count < 1 || count > selected.quantity || busy) return;
    await change(base + "/self-requests", { requirementId: selected.id, quantity: count }, "Request submitted.");
    setQuantity("");
  }

  async function change(url: string, body: object, confirmation: string, version?: number) {
    if (busy) return;
    setBusy(true); setError(""); setStatus("");
    try {
      await post<SelfRequest>(url, body, version);
      setStatus(confirmation);
      ownPages.reset();
      setLoading(true);
      setReload(value => value + 1);
    } catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  return <section className="page-shell">
    <PageHeader eyebrow="Workspace" title="My resource requests" description="Request a resource for a project that has granted you access, and track its progress." />
    {error && <Notice tone="danger" role="alert">{error} <Button onClick={() => { setError(""); setReload(value => value + 1); }}>Reload records</Button></Notice>}
    {status && <Notice tone="success" role="status">{status}</Notice>}
    <GlassPanel className="list-panel" tilt={false}>
      <h2>Request a resource</h2>
      {!projects.items.length && <p>No eligible projects are available on this page.</p>}
      <form className="form-grid" onSubmit={event => void submit(event)}>
        <label>Project<select value={selectedProject} onChange={event => {
          setProject(event.target.value); setRequirement(""); setRequirements({ items: [], nextCursor: null });
        }}><option value="">Choose a project</option>
          {projects.items.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}
        </select></label>
        <label>Resource needed<select value={selectedRequirement} disabled={!selectedProject}
          onChange={event => { setRequirement(event.target.value); setQuantity(""); }}>
          <option value="">Choose a requirement</option>
          {requirements.items.map(row => <option key={row.id} value={row.id}>{row.resourceName} · up to {row.quantity}</option>)}
        </select></label>
        <label>Quantity<input type="number" value={quantity} onChange={event => setQuantity(event.target.value)}
          min={1} max={selected?.quantity} step={1} disabled={!selected} required /></label>
        <Button type="submit" variant="primary" disabled={!selected || busy || Boolean(error)}>Submit request</Button>
      </form>
      {projects.nextCursor && <Button onClick={() => {
        setProject(""); setRequirement(""); setRequirements({ items: [], nextCursor: null });
        if (projects.nextCursor) projectPages.move(projects.nextCursor);
      }}>More eligible projects</Button>}
      {projectPages.page > 1 && <Button onClick={() => {
        setProject(""); setRequirement(""); setRequirements({ items: [], nextCursor: null }); projectPages.move("previous");
      }}>Previous eligible projects</Button>}
      {requirements.nextCursor && <Button onClick={() => {
        setRequirement(""); if (requirements.nextCursor) requirementPages.move(requirements.nextCursor);
      }}>More requirements</Button>}
      {requirementPages.page > 1 && <Button onClick={() => { setRequirement(""); requirementPages.move("previous"); }}>Previous requirements</Button>}
    </GlassPanel>
    <GlassPanel className="list-panel" tilt={false}>
      <h2>Request history</h2>
      {loading ? <p role="status">Loading requests…</p> : !items.items.length ? <p>You have no requests on this page.</p>
        : <ul aria-label="My requests">{items.items.map(row => <li key={row.id}>
          <strong>{row.resourceName}</strong> · {row.projectName} · {row.quantity} · {row.status} · {formatManila(row.createdAt)}
          {row.status === "PENDING" && <Button disabled={busy || Boolean(error)} onClick={() =>
            void change(base + "/self-requests/" + encodeURIComponent(row.id) + "/cancel", {}, "Request cancelled.", row.version)}>
            Cancel request for {row.resourceName}
          </Button>}
        </li>)}</ul>}
      <PageNavigation label="Request history pages" page={ownPages.page} count={items.items.length} hasNext={Boolean(items.nextCursor)} loading={loading}
        onPrevious={() => { setLoading(true); ownPages.move("previous"); }}
        onNext={() => { if (items.nextCursor) { setLoading(true); ownPages.move(items.nextCursor); } }} />
    </GlassPanel>
    {canManage && <RequestAccessPanel orgId={orgId} onChange={() => setReload(value => value + 1)} />}
  </section>;
}

function RequestAccessPanel({ orgId, onChange }: { orgId: string; onChange(): void }) {
  const [projects, setProjects] = useState<WorkspacePage<ProjectWork>>({ items: [], nextCursor: null });
  const [project, setProject] = useState("");
  const [member, setMember] = useState("");
  const [members, setMembers] = useState<WorkspacePage<MembershipOption>>({ items: [], nextCursor: null });
  const [current, setCurrent] = useState<Entitlement | null>(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const [reload, setReload] = useState(0);
  const projectPages = usePageCursors(orgId);
  const memberPages = usePageCursors(orgId + ":" + project);
  const entitlement = path(orgId) + "/projects/" + encodeURIComponent(project) + "/request-membership";

  useEffect(() => {
    const controller = new AbortController();
    void projectWorkApi.projects(orgId, projectPages.cursor, controller.signal)
      .then(data => { if (!controller.signal.aborted) setProjects(data); })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [orgId, projectPages.cursor]);

  useEffect(() => {
    if (!project) return;
    const controller = new AbortController();
    void projectWorkApi.borrowers(orgId, project, memberPages.cursor, "", controller.signal)
      .then(data => { if (!controller.signal.aborted) setMembers(data); })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [orgId, project, memberPages.cursor]);

  useEffect(() => {
    if (!project || !member) return;
    const controller = new AbortController();
    void get<Entitlement>(entitlement + "?membershipId=" + encodeURIComponent(member), controller.signal)
      .then(data => { if (!controller.signal.aborted) setCurrent(data); })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [project, member, entitlement, reload]);

  async function update() {
    if (!current || current.projectId !== project || current.membershipId !== member || busy) return;
    setBusy(true); setStatus(""); setError("");
    try {
      const result = await post<Entitlement>(entitlement, { membershipId: member, granted: !current.granted }, current.version);
      setCurrent(result);
      setStatus(result.granted ? "Request access granted." : "Request access revoked.");
      onChange();
    } catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  function resetMember() { setMember(""); setCurrent(null); setError(""); setStatus(""); }

  return <GlassPanel className="list-panel" tilt={false}>
    <h2>Project request access</h2>
    {error && <Notice tone="danger" role="alert">{error}
      {member && <Button onClick={() => { setError(""); setCurrent(null); setReload(value => value + 1); }}>Reload access</Button>}
    </Notice>}
    {status && <Notice tone="success" role="status">{status}</Notice>}
    <div className="form-grid">
      <label>Project to manage<select value={project} disabled={busy} onChange={event => {
        setProject(event.target.value); setMembers({ items: [], nextCursor: null }); resetMember();
      }}><option value="">Choose a project</option>
        {projects.items.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}
      </select></label>
      <label>Membership<select value={member} disabled={!project || busy}
        onChange={event => { resetMember(); setMember(event.target.value); }}><option value="">Choose a membership</option>
        {members.items.map(row => <option key={row.id} value={row.id}>{row.displayName}</option>)}
      </select></label>
      {current && <><p>Request access {current.granted ? "granted" : "unassigned"}</p>
        <Button type="button" disabled={busy || Boolean(error)} onClick={() => void update()}>
          {current.granted ? "Revoke request access" : "Grant request access"}
        </Button></>}
    </div>
    <PageNavigation label="Projects to manage" page={projectPages.page} count={projects.items.length} hasNext={Boolean(projects.nextCursor)}
      loading={busy} onPrevious={() => { setProject(""); resetMember(); projectPages.move("previous"); }}
      onNext={() => { if (projects.nextCursor) { setProject(""); resetMember(); projectPages.move(projects.nextCursor); } }} />
    {project && <PageNavigation label="Memberships to manage" page={memberPages.page} count={members.items.length} hasNext={Boolean(members.nextCursor)}
      loading={busy} onPrevious={() => { resetMember(); memberPages.move("previous"); }}
      onNext={() => { if (members.nextCursor) { resetMember(); memberPages.move(members.nextCursor); } }} />}
  </GlassPanel>;
}
