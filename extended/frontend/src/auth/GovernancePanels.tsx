import { useEffect, useState, type FormEvent } from "react";
import { ApiError } from "../api/client";
import { identityApi, type GovernanceMember, type Role } from "../api/extended";
import { governanceApi, type InvitationMetadata, type InvitationPage, type InvitationStatus, type PendingTransfer } from "../api/governance";
import { Button, GlassPanel, Notice, PageNavigation, PanelHeading, StatusBadge, usePageCursors } from "../ui";
import { errorText, useAuth } from "./AuthContext";

type GrantRole = Exclude<Role, "OWNER">;
type Result<T> = { phase: "loading" } | { phase: "error"; error: string } | { phase: "ready"; value: T };
type Feedback = { tone: "success" | "danger" | "warning"; text: string };

const formatExpiry = new Intl.DateTimeFormat("en-PH", { dateStyle: "medium", timeStyle: "short" });
const invitationStatuses: InvitationStatus[] = ["INVITED", "ACCEPTED", "REVOKED", "EXPIRED"];

export function InvitationsPanel({ orgId, grantableRoles }: { orgId: string; grantableRoles: readonly GrantRole[] }) {
  const [filter, setFilter] = useState<InvitationStatus | "">("");
  const { cursor, page, move, reset } = usePageCursors(orgId + "/" + filter);
  const [list, setList] = useState<Result<InvitationPage>>({ phase: "loading" });
  const [revision, setRevision] = useState(0);
  const [role, setRole] = useState<GrantRole>("MEMBER");
  const [token, setToken] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const request = new AbortController();
    void governanceApi.invitations(orgId, cursor, filter, request.signal).then(value => {
      if (!request.signal.aborted) setList({ phase: "ready", value });
    }).catch(cause => {
      if (!request.signal.aborted) setList({ phase: "error", error: errorText(cause) });
    });
    return () => request.abort();
  }, [orgId, cursor, filter, revision]);

  const refresh = () => {
    setList({ phase: "loading" });
    setRevision(previous => previous + 1);
  };
  const run = async (action: () => Promise<void>, success: string) => {
    setBusy(true);
    setFeedback(null);
    try {
      await action();
      setFeedback({ tone: "success", text: success });
    } catch (cause) {
      setFeedback({ tone: cause instanceof ApiError && cause.code === "POST_OUTCOME_UNCERTAIN" ? "warning" : "danger",
        text: errorText(cause) });
    } finally {
      refresh();
      setBusy(false);
    }
  };
  const create = () => {
    setToken(null);
    void run(async () => {
      const result = await identityApi.invite(orgId, role);
      setToken(result.data.bearerToken);
    }, "Invitation created. Copy its token before closing the reveal.");
  };
  const copyToken = async (displayedToken: string) => {
    try {
      if (!navigator.clipboard) throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(displayedToken);
    } catch {
      setFeedback({ tone: "warning", text: "Copy was unavailable. Select and copy the displayed token." });
    }
  };
  const revoke = (invitation: InvitationMetadata) => {
    if (!window.confirm("Revoke this " + invitation.role + " invitation?")) return;
    setToken(null);
    void run(async () => { await governanceApi.revokeInvitation(orgId, invitation); }, "Invitation revoked.");
  };
  const rows = list.phase === "ready" ? list.value.items : [];
  const next = list.phase === "ready" ? list.value.nextCursor : null;

  return <GlassPanel className="form-panel" tilt={false}>
    <PanelHeading title="Invitations"><Button onClick={refresh} disabled={busy || list.phase === "loading"}>Refresh invitations</Button></PanelHeading>
    {feedback && <Notice tone={feedback.tone}>{feedback.text}</Notice>}
    <div className="row-actions">
      <label>Grant role<select value={role} disabled={busy} onChange={event => setRole(event.target.value as GrantRole)}>
        {grantableRoles.map(value => <option key={value}>{value}</option>)}
      </select></label>
      <Button variant="primary" disabled={busy} onClick={create}>Create invitation</Button>
    </div>
    {token && <div className="token-reveal"><strong>Bearer token shown once</strong><code>{token}</code>
      <div className="row-actions">
        <Button onClick={() => void copyToken(token)}>Copy token</Button>
        <Button onClick={() => setToken(null)}>Hide token</Button>
      </div>
      <p>Send the token using your approved private method.</p>
    </div>}
    <label>Invitation status<select value={filter} disabled={busy} onChange={event => {
      reset();
      setList({ phase: "loading" });
      setFilter(event.target.value as InvitationStatus | "");
    }}>
      <option value="">All statuses</option>
      {invitationStatuses.map(status => <option key={status}>{status}</option>)}
    </select></label>
    {list.phase === "error" && <><Notice tone="danger">{list.error}</Notice>
      <Button onClick={() => { reset(); refresh(); }}>Return to first invitation page</Button></>}
    {list.phase === "ready" && (rows.length ? <div className="member-list">
      {rows.map(invitation => <article className="member-row" key={invitation.id}>
        <div><strong>{invitation.role}</strong><p>
          <StatusBadge tone={invitation.effectiveStatus === "INVITED" ? "blue" : "neutral"}>{invitation.effectiveStatus}</StatusBadge>{" "}
          <time dateTime={invitation.expiresAt}>{formatExpiry.format(new Date(invitation.expiresAt))}</time>
        </p></div>
        {invitation.effectiveStatus === "INVITED" && <Button disabled={busy} variant="danger"
          onClick={() => revoke(invitation)}>Revoke {invitation.role} invitation</Button>}
      </article>)}
    </div> : <p>No invitations match this page.</p>)}
    <PageNavigation label="Invitation pages" page={page} count={rows.length} hasNext={next !== null}
      loading={busy || list.phase === "loading"} unavailable={list.phase === "error"}
      onPrevious={() => { setList({ phase: "loading" }); move(null); }}
      onNext={() => { if (next) { setList({ phase: "loading" }); move(next); } }} />
  </GlassPanel>;
}

interface TransferPanelProps {
  orgId: string;
  role: Role;
  ownMembershipId?: string;
  recipients: GovernanceMember[];
  membersLoading: boolean;
  membershipPage: number;
}

export function OwnershipTransferPanel({ orgId, role, ownMembershipId, recipients, membersLoading, membershipPage }: TransferPanelProps) {
  const { reload } = useAuth();
  const [pending, setPending] = useState<Result<{ transfer: PendingTransfer | null; etag: string | null }>>({ phase: "loading" });
  const [revision, setRevision] = useState(0);
  const [busy, setBusy] = useState(false);
  const [password, setPassword] = useState("");
  const [feedback, setFeedback] = useState<Feedback | null>(null);

  useEffect(() => {
    const request = new AbortController();
    void governanceApi.pendingTransfer(orgId, request.signal).then(({ data, etag }) => {
      if (request.signal.aborted) return;
      if (data.transfer && etag !== ('"v' + data.transfer.version + '"')) {
        setPending({ phase: "error", error: "The server did not return a matching transfer version." });
      } else setPending({ phase: "ready", value: { transfer: data.transfer, etag } });
    }).catch(cause => {
      if (!request.signal.aborted) setPending({ phase: "error", error: errorText(cause) });
    });
    return () => request.abort();
  }, [orgId, revision]);

  const refresh = () => {
    setPending({ phase: "loading" });
    setRevision(previous => previous + 1);
  };
  const run = async (action: () => Promise<unknown>, success: string, changesRole = false) => {
    setBusy(true);
    setFeedback(null);
    try {
      await action();
      setFeedback({ tone: "success", text: success });
      if (changesRole) await reload();
    } catch (cause) {
      const uncertain = cause instanceof ApiError && cause.code === "POST_OUTCOME_UNCERTAIN";
      setFeedback({ tone: uncertain ? "warning" : "danger", text: errorText(cause) });
      if (changesRole && (uncertain || (cause instanceof ApiError && [404, 409, 412].includes(cause.status))))
        await reload();
    } finally {
      refresh();
      setBusy(false);
    }
  };
  const start = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const recipient = new FormData(event.currentTarget).get("target");
    if (typeof recipient !== "string" || !recipients.some(member => member.id === recipient)) return;
    setPassword("");
    void run(() => identityApi.startOwnershipTransfer(orgId, recipient, password), "Ownership transfer started.");
  };
  const transfer = pending.phase === "ready" ? pending.value.transfer : null;
  const etag = pending.phase === "ready" ? pending.value.etag : null;
  const canStart = pending.phase === "ready" && transfer === null && role === "OWNER";

  return <GlassPanel className="form-panel" tilt={false}>
    <PanelHeading title={role === "OWNER" ? "Ownership transfer" : "Accept ownership transfer"}><Button onClick={refresh}
      disabled={busy || pending.phase === "loading"}>Refresh transfer</Button></PanelHeading>
    {feedback && <Notice tone={feedback.tone}>{feedback.text}</Notice>}
    {pending.phase === "loading" && <p role="status">Loading transfer…</p>}
    {pending.phase === "error" && <Notice tone="danger">{pending.error}</Notice>}
    {pending.phase === "ready" && !transfer && <p>No pending transfer is available.</p>}
    {canStart && <form className="auth-form" onSubmit={start}>
      <label>Recipient membership<select key={membershipPage} name="target" required disabled={busy || membersLoading}>
        <option value="">Choose an active administrator</option>
        {recipients.map(member => <option key={member.id} value={member.id}>{member.displayName}</option>)}
      </select></label>
      <p className="quiet-note">Choose an administrator from the current membership page.</p>
      <label>Current password<input type="password" autoComplete="current-password" required
        value={password} onChange={event => setPassword(event.target.value)} /></label>
      <Button type="submit" disabled={busy || membersLoading || !recipients.length}>Start transfer</Button>
    </form>}
    {transfer && etag && <div>
      <p>Pending until <time dateTime={transfer.expiresAt}>{formatExpiry.format(new Date(transfer.expiresAt))}</time>.</p>
      {role === "OWNER" && transfer.fromMembershipId === ownMembershipId && <Button variant="danger" disabled={busy}
        onClick={() => {
          if (window.confirm("Revoke this ownership transfer?"))
            void run(() => governanceApi.revokeTransfer(orgId, transfer.id, etag), "Ownership transfer revoked.");
        }}>Revoke transfer</Button>}
      {role === "ADMIN" && transfer.toMembershipId === ownMembershipId && <Button variant="primary" disabled={busy}
        onClick={() => {
          if (window.confirm("Accept ownership of this organization?"))
            void run(() => identityApi.acceptOwnershipTransfer(orgId, transfer.id, etag), "Ownership transfer accepted.", true);
        }}>Accept transfer</Button>}
    </div>}
  </GlassPanel>;
}
