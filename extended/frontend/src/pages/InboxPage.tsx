import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { request } from "../api/client";
import type { Role } from "../api/extended";
import { explainError } from "../domain";
import { Button, GlassPanel, Notice, PageHeader } from "../ui";

interface Inbox {
  ownPendingRequests: number; pendingApprovals: number | null; issuedAllocations: number | null;
  overdueAllocations: number | null; shortageRequirements: number | null;
}

export function InboxPage({ orgId, role }: { orgId: string; role: Role }) {
  const [rows, setRows] = useState<Inbox | null>(null);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    void request<Inbox>("/v2/orgs/" + encodeURIComponent(orgId) + "/inbox", "GET", undefined, { signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) { setRows(data); setError(""); } })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [orgId, reload]);
  const assignment = role === "LEAD" ? "/project-work" : "/allocations";
  const shortage = role === "LEAD" ? "/project-work" : "/requirements";
  return <section className="page-shell">
    <PageHeader eyebrow="Workspace" title="Inbox" description="Review requests, custody, and requirements within your role." />
    <GlassPanel className="list-panel" tilt={false}>
      {error ? <Notice tone="danger">{error} <Button onClick={() => { setError(""); setReload(value => value + 1); }}>Retry</Button></Notice>
        : !rows ? <p role="status">Loading inbox…</p>
          : <ul aria-label="Inbox summaries">
            <li><Link to="/my-requests">My pending requests</Link> · {rows.ownPendingRequests}</li>
            {rows.pendingApprovals !== null && <li><Link to={assignment + (role === "LEAD" ? "" : "?status=PENDING")}>Pending approvals</Link> · {rows.pendingApprovals}</li>}
            {rows.issuedAllocations !== null && <li><Link to={assignment + (role === "LEAD" ? "" : "?status=ISSUED")}>Issued allocations</Link> · {rows.issuedAllocations}</li>}
            {rows.overdueAllocations !== null && <li><Link to={assignment + (role === "LEAD" ? "" : "?status=ISSUED")}>Overdue custody</Link> · {rows.overdueAllocations}</li>}
            {rows.shortageRequirements !== null && <li><Link to={shortage}>Requirements with shortages</Link> · {rows.shortageRequirements}</li>}
          </ul>}
    </GlassPanel>
  </section>;
}
