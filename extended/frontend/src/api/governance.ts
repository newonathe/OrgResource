import { ApiError, request } from "./client";
import type { Role } from "./extended";

export type InvitationStatus = "INVITED" | "ACCEPTED" | "REVOKED" | "EXPIRED";

export interface InvitationMetadata {
  id: string;
  role: Exclude<Role, "OWNER">;
  status: InvitationStatus;
  effectiveStatus: InvitationStatus;
  expiresAt: string;
  version: number;
}

export interface InvitationPage {
  items: InvitationMetadata[];
  nextCursor: string | null;
}

export interface PendingTransfer {
  id: string;
  fromMembershipId: string;
  toMembershipId: string;
  status: "PENDING";
  expiresAt: string;
  version: number;
}

const base = (orgId: string) => "/api/v2/orgs/" + encodeURIComponent(orgId);

function invalidResponse(status: number): never {
  throw new ApiError(status, "INVALID_SERVER_RESPONSE", "The server returned invalid governance metadata.");
}

function validExpiry(value: string) {
  return typeof value === "string" && Number.isFinite(Date.parse(value));
}

export const governanceApi = {
  invitations: (orgId: string, cursor: string | null, status: InvitationStatus | "", signal: AbortSignal) => {
    const query = new URLSearchParams({ limit: "25" });
    if (cursor) query.set("cursor", cursor);
    if (status) query.set("status", status);
    return request<InvitationPage>(base(orgId) + "/invitations?" + query, "GET", undefined, { signal })
      .then(({ data, status: code }) => {
        if (!data || !Array.isArray(data.items) || data.nextCursor !== null && typeof data.nextCursor !== "string" ||
            data.items.some(item => !item || typeof item.id !== "string" || !validExpiry(item.expiresAt) ||
              !Number.isSafeInteger(item.version) || item.version < 0)) invalidResponse(code);
        return data;
      });
  },
  revokeInvitation: (orgId: string, invitation: InvitationMetadata) =>
    request(base(orgId) + "/invitations/" + encodeURIComponent(invitation.id) + "/revoke", "POST", undefined,
      { headers: { "If-Match": '"v' + invitation.version + '"' } }),
  pendingTransfer: (orgId: string, signal: AbortSignal) =>
    request<{ transfer: PendingTransfer | null }>(base(orgId) + "/transfers/pending", "GET", undefined, { signal })
      .then(result => {
        const transfer = result.data?.transfer;
        if (transfer !== null && (!transfer || transfer.status !== "PENDING" || typeof transfer.id !== "string" ||
            typeof transfer.fromMembershipId !== "string" || typeof transfer.toMembershipId !== "string" ||
            !validExpiry(transfer.expiresAt) || !Number.isSafeInteger(transfer.version) ||
            transfer.version < 0)) invalidResponse(result.status);
        return result;
      }),
  revokeTransfer: (orgId: string, transferId: string, etag: string) =>
    request(base(orgId) + "/transfers/" + encodeURIComponent(transferId) + "/revoke", "POST", undefined,
      { headers: { "If-Match": etag } }),
};
