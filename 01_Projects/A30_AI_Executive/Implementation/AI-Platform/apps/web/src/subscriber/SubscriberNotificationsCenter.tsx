import React, { useCallback, useEffect, useState } from "react";
import { apiFetch, ApiList } from "../api/client";
import { Badge, Button, Card } from "../components/ui";
import { useI18n } from "../i18n/I18nContext";

/**
 * C06: subscriber's own notifications center. Lists user-scoped notifications
 * and marks individual ones read via POST /notifications/{id}/read.
 */
export function SubscriberNotificationsCenter() {
  const { t } = useI18n();
  const [items, setItems] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(false);
  const [markingId, setMarkingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<ApiList>("/notifications");
      setItems(res.items || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const markRead = useCallback(async (id: string) => {
    setMarkingId(id);
    setError(null);
    try {
      await apiFetch(`/notifications/${encodeURIComponent(id)}/read`, { method: "POST" });
      setItems((prev) => prev.map((n) => (String(n.id) === id ? { ...n, read_at: new Date().toISOString() } : n)));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setMarkingId(null);
    }
  }, []);

  const unread = items.filter((n) => !n.read_at).length;

  return (
    <Card
      title={t("subNotificationsTitle")}
      actions={
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          {unread > 0 && <Badge tone="warning">{t("subNotificationsUnread")}: {unread}</Badge>}
          <Button variant="secondary" onClick={() => void load()} disabled={loading}>
            {t("subRefresh")}
          </Button>
        </div>
      }
    >
      {error && <p className="text-danger">{error}</p>}
      {items.length === 0 && !loading && <span>{t("subNotificationsEmpty")}</span>}
      {items.length > 0 && (
        <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "flex", flexDirection: "column", gap: 8 }}>
          {items.map((n) => {
            const id = String(n.id);
            const isRead = Boolean(n.read_at);
            return (
              <li
                key={id}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 12,
                  padding: "8px 10px",
                  borderRadius: 8,
                  background: isRead ? "transparent" : "var(--bg-elevated)",
                }}
              >
                <div style={{ opacity: isRead ? 0.65 : 1 }}>
                  <div style={{ fontWeight: isRead ? 400 : 600 }}>{String(n.title || "")}</div>
                  {Boolean(n.body) && <div style={{ fontSize: 13 }}>{String(n.body)}</div>}
                  <div style={{ fontSize: 12 }} className="text-muted">
                    {String(n.notification_type || "")} · {String(n.created_at || "").slice(0, 19).replace("T", " ")}
                  </div>
                </div>
                {!isRead && (
                  <Button variant="secondary" onClick={() => void markRead(id)} disabled={markingId === id}>
                    {t("subNotificationsMarkRead")}
                  </Button>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </Card>
  );
}
