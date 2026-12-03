import React, { useCallback, useEffect, useState } from "react";
import { apiFetch, ApiList, friendlyError } from "../api/client";
import { Badge, Button, Card } from "../components/ui";
import { statusLabel } from "../i18n/statusLabel";
import { formatDateTime } from "../i18n/formatTime";
import { useI18n } from "../i18n/I18nContext";

/**
 * C04: subscriber's own documents list. Self-fetches /documents
 * (tenant-scoped on the API) and shows filename, type, size, processing
 * status and upload date.
 */
export function SubscriberDocumentsList() {
  const { t, lang } = useI18n();
  const [docs, setDocs] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<ApiList>("/documents?limit=100");
      setDocs(res.items || []);
    } catch (err) {
      setError(friendlyError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const fmtSize = (bytes: unknown): string => {
    const n = Number(bytes);
    if (!Number.isFinite(n) || n < 0) return "";
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
    return `${(n / (1024 * 1024)).toFixed(1)} MB`;
  };

  const statusTone = (status: string): "neutral" | "success" | "warning" | "danger" => {
    if (["ready", "processed", "indexed"].includes(status)) return "success";
    if (["failed", "error"].includes(status)) return "danger";
    if (["pending", "processing", "uploading"].includes(status)) return "warning";
    return "neutral";
  };

  return (
    <Card
      actions={
        <Button variant="secondary" onClick={() => void load()} disabled={loading}>
          {t("subRefresh")}
        </Button>
      }
    >
      {error && <p className="text-danger" role="alert">{error}</p>}
      {docs.length === 0 && !loading && <span>{t("subDocsEmpty")}</span>}
      {docs.length > 0 && (
        <table className="data-table">
          <thead>
            <tr>
              <th scope="col">{t("subDocsColName")}</th>
              <th scope="col">{t("subDocsColType")}</th>
              <th scope="col">{t("subDocsColSize")}</th>
              <th scope="col">{t("subDocsColStatus")}</th>
              <th scope="col">{t("subDocsColUploaded")}</th>
            </tr>
          </thead>
          <tbody>
            {docs.map((doc) => (
              <tr key={String(doc.id)}>
                <td dir="auto">{String(doc.filename || "")}</td>
                <td>{String(doc.mime_type || "")}</td>
                <td>{fmtSize(doc.size_bytes)}</td>
                <td>
                  <Badge tone={statusTone(String(doc.status || ""))}>{statusLabel(t, doc.status || "")}</Badge>
                </td>
<td dir="ltr">{formatDateTime(doc.created_at, lang)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Card>
  );
}
