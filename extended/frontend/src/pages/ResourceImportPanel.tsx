import { useState } from "react";
import { request } from "../api/client";
import { newOperationIdentity, type OperationIdentity } from "../api/extended";
import { explainError, isUncertain } from "../domain";
import { Button, GlassPanel, Notice } from "../ui";

interface Preview {
  formatVersion: number; normalizedDigest: string | null; valid: boolean; rowCount: number; validCount: number;
  errors: { row: number; column: string; code: string }[];
  preview: { row: number; name: string; totalQuantity: number; type: string; stewardDepartmentId: number | null }[];
  previewTruncated: boolean; errorsTruncated: boolean;
}
interface Receipt { operationId: string; createdCount: number; resourceIds: string[] }

export function ResourceImportPanel({ orgId, onComplete }: { orgId: string; onComplete(): void }) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [identity, setIdentity] = useState<OperationIdentity | null>(null);
  const [receipt, setReceipt] = useState<Receipt | null>(null);
  const [uncertain, setUncertain] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const route = "/v2/orgs/" + encodeURIComponent(orgId) + "/resource-imports";

  async function previewFile() {
    if (!file || busy || uncertain) return;
    setBusy(true); setError(""); setPreview(null); setIdentity(null); setReceipt(null);
    const data = new FormData();
    data.append("file", file);
    try {
      setPreview((await request<Preview>(route + "/preview", "POST", data, { multipart: true })).data);
    } catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  function showReceipt(result: Receipt) {
    setReceipt(result); setUncertain(false); setError("");
    onComplete();
  }

  async function commit() {
    if (!file || !preview?.valid || !preview.normalizedDigest || busy || receipt) return;
    const operation = identity ?? newOperationIdentity();
    setIdentity(operation); setBusy(true); setError("");
    const data = new FormData();
    data.append("file", file);
    data.append("operationId", operation.operationId);
    data.append("previewDigest", preview.normalizedDigest);
    try {
      showReceipt((await request<Receipt>(route, "POST", data, {
        multipart: true, headers: { "Idempotency-Key": operation.idempotencyKey },
      })).data);
    } catch (reason) {
      if (isUncertain(reason)) setUncertain(true);
      setError(explainError(reason));
    } finally { setBusy(false); }
  }

  async function findReceipt() {
    if (!identity || busy) return;
    setBusy(true); setError("");
    try { showReceipt((await request<Receipt>(route + "/" + encodeURIComponent(identity.operationId), "GET")).data); }
    catch (reason) { setError(explainError(reason)); }
    finally { setBusy(false); }
  }

  return <GlassPanel className="list-panel" tilt={false}>
    <h2>Import resources from CSV</h2>
    <p>Use up to 1,000 rows or 1 MiB. Each row creates a new resource. Headers must be name, type, quantity, department, unit, category, location, description.</p>
    {error && <Notice tone="danger" role="alert">{error}</Notice>}
    {uncertain && <Notice tone="warning" role="status">Check the operation receipt or retry this same file and operation.</Notice>}
    {receipt && <Notice tone="success" role="status">{receipt.createdCount} resources created.</Notice>}
    <div className="form-grid">
      <label>Resource CSV file<input type="file" accept=".csv,text/csv" disabled={busy || uncertain} onChange={event => {
        const chosen = event.target.files?.[0];
        setPreview(null); setIdentity(null); setReceipt(null);
        if (chosen && chosen.size > 1024 * 1024) { setFile(null); setError("The CSV may be at most 1 MiB."); }
        else { setFile(chosen ?? null); setError(""); }
      }} /></label>
      <Button onClick={() => void previewFile()} disabled={!file || busy || uncertain}>Preview resources</Button>
    </div>
    {busy && <p role="status">Working on the import…</p>}
    {preview && <div>
      <h3>Preview</h3>
      <p>{preview.validCount} valid of {preview.rowCount} rows.</p>
      {preview.previewTruncated && <p>Showing the first 50 valid rows.</p>}
      {preview.errorsTruncated && <p>Showing the first 100 errors.</p>}
      {!!preview.errors.length && <ul aria-label="CSV row errors">{preview.errors.map(errorRow =>
        <li key={errorRow.row}>Row {errorRow.row}, {errorRow.column}: {errorRow.code.replaceAll("_", " ").toLowerCase()}</li>)}</ul>}
      {!!preview.preview.length && <ul aria-label="CSV preview">{preview.preview.map(row =>
        <li key={row.row}>{row.name} · {row.type === "REUSABLE" ? "Reusable" : "Consumable"} · {row.totalQuantity}</li>)}</ul>}
      {preview.valid && !receipt && <Button variant="primary" disabled={busy} onClick={() => void commit()}>
        {uncertain ? "Retry the same import" : "Create these resources"}
      </Button>}
      {uncertain && <Button disabled={busy} onClick={() => void findReceipt()}>Check import receipt</Button>}
    </div>}
  </GlassPanel>;
}
