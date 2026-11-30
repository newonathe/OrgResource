import { useEffect, useState } from "react";
import { request } from "../api/client";
import { newOperationIdentity, type OperationIdentity } from "../api/extended";
import { explainError, isUncertain } from "../domain";
import { Button, Notice } from "../ui";

interface Custody {
  status: string; version: number; issuedQuantity: number; outstandingQuantity: number;
  usableReturnedQuantity: number; damagedWrittenOffQuantity: number; lostWrittenOffQuantity: number;
}
interface Projection {
  asOf: string; totalQuantity: number; currentAvailableQuantity: number; plannedPeakCommitment: number;
  conservativeAvailableQuantity: number; overdueOutstandingQuantity: number; assumptions: string[]; guaranteed: boolean;
}

const timeoutNotice = "The outcome is uncertain. Retry the same settlement to recover its receipt safely.";

export function SettlementPanel({ orgId, allocationId, onChange }: {
  orgId: string; allocationId: string; onChange(): void;
}) {
  const [custody, setCustody] = useState<Custody | null>(null);
  const [kind, setKind] = useState("RETURN_USABLE");
  const [quantity, setQuantity] = useState("");
  const [approvedLoss, setApprovedLoss] = useState(false);
  const [identity, setIdentity] = useState<OperationIdentity | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [uncertain, setUncertain] = useState(false);
  const [reload, setReload] = useState(0);
  const route = "/v2/orgs/" + encodeURIComponent(orgId) + "/allocations/" + encodeURIComponent(allocationId) + "/settlements";
  const amount = Number(quantity);
  const valid = custody && Number.isInteger(amount) && amount >= 1 && amount <= custody.outstandingQuantity;

  useEffect(() => {
    const controller = new AbortController();
    void request<Custody>(route, "GET", undefined, { signal: controller.signal })
      .then(result => { if (!controller.signal.aborted) setCustody(result.data); })
      .catch(reason => { if (!controller.signal.aborted) setError(explainError(reason)); });
    return () => controller.abort();
  }, [route, reload]);

  async function record() {
    if (!custody || !valid || busy || (kind !== "RETURN_USABLE" && !approvedLoss)) return;
    const op = identity ?? newOperationIdentity();
    setIdentity(op); setError(""); setStatus(""); setBusy(true);
    try {
      await request(route, "POST", { operationId: op.operationId, kind, quantity: amount }, {
        headers: { "If-Match": '"v' + custody.version + '"', "Idempotency-Key": op.idempotencyKey },
      });
      setQuantity(""); setApprovedLoss(false); setUncertain(false); setIdentity(null);
      setStatus("Settlement recorded."); setReload(value => value + 1);
      onChange();
    } catch (reason) {
      setUncertain(isUncertain(reason));
      setError(isUncertain(reason) ? timeoutNotice : explainError(reason));
      if (!isUncertain(reason)) setIdentity(null);
    } finally { setBusy(false); }
  }

  return <section className="sheet-section">
    <h3>Issued custody</h3>
    {error && <Notice tone="danger" role="alert">{error} {!uncertain && <Button onClick={() => {
      setError(""); setReload(value => value + 1);
    }}>Reload custody</Button>}</Notice>}
    {status && <Notice tone="success" role="status">{status}</Notice>}
    {!custody && !error && <p role="status">Loading custody…</p>}
    {custody && <>
      <p>{custody.outstandingQuantity} outstanding · {custody.usableReturnedQuantity} returned usable · {custody.damagedWrittenOffQuantity} written off as damaged · {custody.lostWrittenOffQuantity} written off as lost</p>
      {custody.status === "ISSUED" && <form className="auth-form" onSubmit={event => { event.preventDefault(); void record(); }}>
        <label>Settlement action<select disabled={busy || uncertain} value={kind} onChange={event => {
          setKind(event.target.value); setApprovedLoss(false); setIdentity(null);
        }}><option value="RETURN_USABLE">Return usable units</option><option value="WRITE_OFF_DAMAGED">Write off damaged units</option><option value="WRITE_OFF_LOST">Write off lost units</option></select></label>
        <label>Quantity to settle<input type="number" min={1} max={custody.outstandingQuantity} required value={quantity}
          disabled={busy || uncertain} onChange={event => { setQuantity(event.target.value); setIdentity(null); }} /></label>
        {kind !== "RETURN_USABLE" && <label><input type="checkbox" checked={approvedLoss} disabled={busy || uncertain}
          onChange={event => setApprovedLoss(event.target.checked)} /> Permanently remove these units from usable stock</label>}
        <Button variant="primary" disabled={busy || !valid || (!uncertain && Boolean(error)) || (kind !== "RETURN_USABLE" && !approvedLoss)}>
          {uncertain ? "Retry same settlement" : "Record settlement"}
        </Button>
      </form>}
    </>}
  </section>;
}

export function ForecastPanel({ path }: { path: string }) {
  const [startAt, setStart] = useState("");
  const [endAt, setEnd] = useState("");
  const [result, setResult] = useState<Projection | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const seconds = (input: string) => input.length === 16 ? input + ":00" : input;

  async function forecast() {
    if (!startAt || !endAt || busy) return;
    setBusy(true); setError(""); setResult(null);
    const query = new URLSearchParams({ startAt: seconds(startAt), endAt: seconds(endAt) });
    try { setResult((await request<Projection>(path + "/reservation-forecast?" + query, "GET")).data); }
    catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  return <section className="sheet-section">
    <h3>Availability forecast</h3>
    <form className="auth-form" onSubmit={event => { event.preventDefault(); void forecast(); }}>
      <label>From, Manila time<input type="datetime-local" value={startAt} required disabled={busy} onChange={event => setStart(event.target.value)} /></label>
      <label>Until, Manila time<input type="datetime-local" value={endAt} required disabled={busy} onChange={event => setEnd(event.target.value)} /></label>
      <Button disabled={busy}>Calculate forecast</Button>
    </form>
    {error && <Notice tone="danger" role="alert">{error}</Notice>}
    {result && <div role="status">
      <p>Conservative availability: {result.conservativeAvailableQuantity}. Current availability: {result.currentAvailableQuantity}.</p>
      <p>Planned peak commitment: {result.plannedPeakCommitment}. Overdue custody: {result.overdueOutstandingQuantity}.</p>
      {result.assumptions.map(line => <p key={line}>{line}</p>)}
    </div>}
  </section>;
}
