import React, { useState } from "react";
import { apiFetch, ApiList } from "../api/client";
import { Badge, Button, Card, ConfirmDialog, MiniBarChart, StateBanner } from "../components/ui";
import { useI18n } from "../i18n/I18nContext";

export function DashboardScreen({
  projects,
  agents,
  tasks,
  approvals,
  budget,
}: {
  projects: Record<string, unknown>[];
  agents: Record<string, unknown>[];
  tasks: Record<string, unknown>[];
  approvals: Record<string, unknown>[];
  budget: Record<string, unknown> | null;
}) {
  const { t } = useI18n();
  const statusCounts = tasks.reduce<Record<string, number>>((acc, item) => {
    const st = String(item.status || "unknown");
    acc[st] = (acc[st] || 0) + 1;
    return acc;
  }, {});

  const chartItems = Object.entries(statusCounts).map(([label, value]) => ({ label, value }));

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="grid-cards">
        <Card title={t("kpiProjects")}><strong style={{ fontSize: 28 }}>{projects.length}</strong></Card>
        <Card title={t("kpiAgents")}><strong style={{ fontSize: 28 }}>{agents.length}</strong></Card>
        <Card title={t("kpiTasks")}><strong style={{ fontSize: 28 }}>{tasks.length}</strong></Card>
        <Card title={t("kpiApprovals")}>
          <strong style={{ fontSize: 28 }}>{approvals.filter((a) => a.status === "pending").length}</strong>
        </Card>
      </div>
      <div className="grid-cards">
        <Card title={t("chartTasksTitle")}>
          {chartItems.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : <MiniBarChart items={chartItems} />}
        </Card>
        <Card title={t("chartUsageTitle")}>
          <p>{t("dailySpend")}: <strong>${String(budget?.daily_spend_usd ?? 0)}</strong> / ${String(budget?.daily_limit_usd ?? 10)}</p>
          <p>{t("monthlySpend")}: <strong>${String(budget?.monthly_spend_usd ?? 0)}</strong> / ${String(budget?.monthly_limit_usd ?? 200)}</p>
        </Card>
      </div>
    </div>
  );
}

export function ConversationsScreen({
  projectId,
  conversations,
  onReload,
}: {
  projectId: string;
  conversations: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [title, setTitle] = useState("");
  const [selectedId, setSelectedId] = useState<string>("");
  const [messages, setMessages] = useState<Record<string, unknown>[]>([]);
  const [content, setContent] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function selectConv(id: string) {
    setSelectedId(id);
    const res = await apiFetch<ApiList>(`/conversations/${id}/messages`);
    setMessages(res.items);
  }

  async function handleCreateConv(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim() || !projectId) return;
    setError(null);
    try {
      const created = await apiFetch<{ id: string }>("/conversations", {
        method: "POST",
        body: JSON.stringify({ project_id: projectId, title: title.trim() }),
      });
      setTitle("");
      await onReload();
      await selectConv(created.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  async function handleSend(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedId || !content.trim()) return;
    await apiFetch(`/conversations/${selectedId}/messages`, {
      method: "POST",
      body: JSON.stringify({ content: content.trim() }),
    });
    setContent("");
    await selectConv(selectedId);
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {error && <StateBanner tone="error" message={error} />}
      <Card title={t("navConversations")}>
        <form onSubmit={handleCreateConv} style={{ display: "flex", gap: 8, marginBottom: 14 }}>
          <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder={t("newConvTitle")} />
          <Button type="submit">{t("create")}</Button>
        </form>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
          {conversations.map((c) => (
            <Button
              key={String(c.id)}
              variant={selectedId === String(c.id) ? "primary" : "secondary"}
              onClick={() => selectConv(String(c.id))}
            >
              {String(c.title)}
            </Button>
          ))}
        </div>
        {selectedId && (
          <div>
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 12, maxHeight: 320, overflowY: "auto" }}>
              {messages.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : messages.map((m) => (
                <div key={String(m.id)} style={{ background: "var(--bg-elevated)", padding: 10, borderRadius: 8 }}>
                  <Badge>{String(m.sender_type)}</Badge> <span style={{ marginInlineStart: 8 }}>{String(m.content)}</span>
                </div>
              ))}
            </div>
            <form onSubmit={handleSend} style={{ display: "flex", gap: 8 }}>
              <input className="input" value={content} onChange={(e) => setContent(e.target.value)} placeholder={t("messagePlaceholder")} />
              <Button type="submit">{t("send")}</Button>
            </form>
          </div>
        )}
      </Card>
    </div>
  );
}

export function TasksScreen({
  projectId,
  tasks,
  onReload,
}: {
  projectId: string;
  tasks: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [prompt, setPrompt] = useState("");
  const [manualTitle, setManualTitle] = useState("");
  const [clarifications, setClarifications] = useState<string[]>([]);
  const [cancelTarget, setCancelTarget] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handlePlan(e: React.FormEvent) {
    e.preventDefault();
    if (!prompt.trim() || !projectId) return;
    setError(null);
    setClarifications([]);
    try {
      const res = await apiFetch<{ plan: { is_ambiguous: boolean; clarification_questions: string[] } }>("/tasks/plan", {
        method: "POST",
        body: JSON.stringify({ project_id: projectId, prompt: prompt.trim(), auto_create_task: true }),
      });
      if (res.plan?.is_ambiguous) {
        setClarifications(res.plan.clarification_questions || []);
      } else {
        setPrompt("");
        await onReload();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  async function handleManualCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!manualTitle.trim() || !projectId) return;
    await apiFetch("/tasks", {
      method: "POST",
      headers: { "Idempotency-Key": crypto.randomUUID() },
      body: JSON.stringify({ project_id: projectId, title: manualTitle.trim(), task_type: "research", priority: 2 }),
    });
    setManualTitle("");
    await onReload();
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {error && <StateBanner tone="error" message={error} />}
      {clarifications.length > 0 && (
        <StateBanner tone="info" message={`${t("clarificationNeeded")} ${clarifications.join(" | ")}`} />
      )}
      <Card title={t("navTasks")}>
        <form onSubmit={handlePlan} style={{ display: "flex", gap: 8, marginBottom: 10 }}>
          <input className="input" value={prompt} onChange={(e) => setPrompt(e.target.value)} placeholder={t("promptPlaceholder")} />
          <Button type="submit">{t("planAndRun")}</Button>
        </form>
        <form onSubmit={handleManualCreate} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
          <input className="input" value={manualTitle} onChange={(e) => setManualTitle(e.target.value)} placeholder={t("manualTaskPlaceholder")} />
          <Button variant="secondary" type="submit">{t("create")}</Button>
        </form>

        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Type</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((tk) => (
                <tr key={String(tk.id)}>
                  <td data-label="Title">{String(tk.title)}</td>
                  <td data-label="Type"><Badge>{String(tk.task_type)}</Badge></td>
                  <td data-label="Status"><Badge tone={tk.status === "completed" ? "success" : tk.status === "failed" ? "danger" : "warning"}>{String(tk.status)}</Badge></td>
                  <td data-label="Actions">
                    {!["completed", "failed", "cancelled", "expired"].includes(String(tk.status)) && (
                      <Button variant="danger" onClick={() => setCancelTarget(String(tk.id))}>{t("cancel")}</Button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
      <ConfirmDialog
        open={cancelTarget !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmDeleteMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setCancelTarget(null)}
        onConfirm={async () => {
          if (cancelTarget) {
            await apiFetch(`/tasks/${cancelTarget}/cancel`, { method: "POST", body: JSON.stringify({ reason: "user_cancelled" }) });
            setCancelTarget(null);
            await onReload();
          }
        }}
      />
    </div>
  );
}

export function AgentsScreen({
  catalog,
  instances,
}: {
  catalog: Record<string, unknown>[];
  instances: Record<string, unknown>[];
}) {
  const { t } = useI18n();
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <Card title={t("navAgents")}>
        <div className="grid-cards">
          {catalog.map((ag) => (
            <div key={String(ag.agent_key)} style={{ background: "var(--bg-elevated)", padding: 14, borderRadius: 8, border: "1px solid var(--border-subtle)" }}>
              <strong>{String(ag.name_ar || ag.agent_key)}</strong>
              <p style={{ fontSize: 13, color: "var(--text-secondary)" }}>{String(ag.responsibility)}</p>
              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                <Badge>max ${String(ag.max_cost_usd)}</Badge>
                <Badge>{String(ag.default_complexity)}</Badge>
              </div>
            </div>
          ))}
        </div>
      </Card>
      <Card title={`Running Instances (${instances.length})`}>
        {instances.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : instances.map((inst) => (
          <div key={String(inst.id)} style={{ padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
            <Badge>{String(inst.state)}</Badge> <span dir="ltr">{String(inst.id).slice(0, 8)}</span>
          </div>
        ))}
      </Card>
    </div>
  );
}
