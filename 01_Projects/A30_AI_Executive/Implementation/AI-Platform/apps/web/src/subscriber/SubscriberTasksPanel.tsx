import React, { useCallback, useEffect, useMemo, useState } from "react";
import { apiFetch, ApiList, friendlyError } from "../api/client";
import { Badge, Button, Card, EmptyState, SkeletonList } from "../components/ui";
import { statusLabel } from "../i18n/statusLabel";
import { formatDateTime } from "../i18n/formatTime";
import { useI18n } from "../i18n/I18nContext";

/**
 * C01: subscriber's own tasks overview. Self-fetches /tasks (tenant-scoped on
 * the API) and summarizes by status with a recent-activity table.
 */
export function SubscriberTasksPanel() {
  const { t, lang } = useI18n();
  const [tasks, setTasks] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<ApiList>("/tasks?limit=100");
      setTasks(res.items || []);
    } catch (err) {
      setError(friendlyError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const counts = useMemo(() => {
    const tally: Record<string, number> = {};
    for (const task of tasks) {
      const status = String(task.status || "unknown");
      tally[status] = (tally[status] || 0) + 1;
    }
    return tally;
  }, [tasks]);

  const statusTone = (status: string): "neutral" | "success" | "warning" | "danger" => {
    if (["completed", "succeeded", "done"].includes(status)) return "success";
    if (["failed", "cancelled"].includes(status)) return "danger";
    if (["running", "in_progress", "pending", "queued"].includes(status)) return "warning";
    return "neutral";
  };

  const recent = useMemo(
    () =>
      [...tasks]
        .sort((a, b) => String(b.created_at || "").localeCompare(String(a.created_at || "")))
        .slice(0, 10),
    [tasks],
  );

  return (
    <Card
      actions={
        <Button variant="secondary" onClick={() => void load()} disabled={loading}>
          {t("subRefresh")}
        </Button>
      }
    >
      {error && <p className="text-danger" role="alert">{error}</p>}
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
        {Object.entries(counts).map(([status, count]) => (
          <Badge key={status} tone={statusTone(status)}>
            {statusLabel(t, status)}: {count}
          </Badge>
        ))}
        {tasks.length === 0 && loading && <SkeletonList rows={2} />}
        {tasks.length === 0 && !loading && <EmptyState message={t("subTasksEmpty")} />}
      </div>
      {recent.length > 0 && (
        <table className="data-table">
          <thead>
            <tr>
              <th scope="col">{t("subTasksColTitle")}</th>
              <th scope="col">{t("subTasksColType")}</th>
              <th scope="col">{t("subTasksColStatus")}</th>
              <th scope="col">{t("subTasksColCreated")}</th>
            </tr>
          </thead>
          <tbody>
            {recent.map((task) => (
              <tr key={String(task.id)}>
                <td data-label={t("subTasksColTitle")} dir="auto">{String(task.title || "")}</td>
                <td data-label={t("subTasksColType")} dir="auto">{String(task.task_type || "")}</td>
                <td data-label={t("subTasksColStatus")}>
                  <Badge tone={statusTone(String(task.status || ""))}>{statusLabel(t, task.status || "")}</Badge>
                </td>
                <td data-label={t("subTasksColCreated")} dir="ltr">{formatDateTime(task.created_at, lang)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Card>
  );
}
