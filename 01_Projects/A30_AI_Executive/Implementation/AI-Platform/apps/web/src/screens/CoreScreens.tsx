import React, { useEffect, useState } from "react";
import { apiFetch, ApiList } from "../api/client";
import { Badge, Button, Card, ConfirmDialog, MiniBarChart, StateBanner } from "../components/ui";
import { useI18n } from "../i18n/I18nContext";
import { TranslationKey } from "../i18n/translations";

export function ProjectsScreen({
  projects,
  activeProjectId,
  onSelectProject,
  onReload,
}: {
  projects: Record<string, unknown>[];
  activeProjectId: string;
  onSelectProject: (id: string) => void;
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [name, setName] = useState("");
  const [key, setKey] = useState("");
  const [description, setDescription] = useState("");
  const [editingId, setEditingId] = useState("");
  const [editName, setEditName] = useState("");
  const [editDescription, setEditDescription] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  async function createProject(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    const normalizedKey = key.trim().toLowerCase();
    if (!/^[a-z0-9_-]{2,64}$/.test(normalizedKey)) {
      setError(t("projectKeyInvalid"));
      return;
    }
    try {
      const created = await apiFetch<{ id: string }>("/projects", {
        method: "POST",
        headers: { "Idempotency-Key": crypto.randomUUID() },
        body: JSON.stringify({ key: normalizedKey, name: name.trim(), description: description.trim() }),
      });
      setName("");
      setKey("");
      setDescription("");
      await onReload();
      onSelectProject(created.id);
      setSuccess(t("projectCreated"));
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  function beginEdit(project: Record<string, unknown>) {
    setEditingId(String(project.id));
    setEditName(String(project.name || ""));
    setEditDescription(String(project.description || ""));
    setError(null);
    setSuccess(null);
  }

  async function saveProject(e: React.FormEvent) {
    e.preventDefault();
    if (!editingId || !editName.trim()) return;
    setError(null);
    setSuccess(null);
    try {
      await apiFetch(`/projects/${editingId}`, {
        method: "PATCH",
        body: JSON.stringify({ name: editName.trim(), description: editDescription.trim() }),
      });
      setEditingId("");
      await onReload();
      setSuccess(t("projectUpdated"));
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  const activeProjects = projects.filter((project) => String(project.status || "active") === "active");

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {error && <StateBanner tone="error" message={error} />}
      {success && <StateBanner tone="success" message={success} />}
      <Card title={t("createProject")}>
        <form onSubmit={createProject} style={{ display: "grid", gap: 10 }}>
          <label>
            <span>{t("projectName")}</span>
            <input className="input" required maxLength={200} value={name} onChange={(e) => setName(e.target.value)} />
          </label>
          <label>
            <span>{t("projectKey")}</span>
            <input className="input" dir="ltr" required minLength={2} maxLength={64} pattern="[a-zA-Z0-9_-]+" value={key} onChange={(e) => setKey(e.target.value)} />
          </label>
          <label>
            <span>{t("projectDescription")}</span>
            <textarea className="input" rows={3} maxLength={2000} value={description} onChange={(e) => setDescription(e.target.value)} />
          </label>
          <div><Button type="submit">{t("createProject")}</Button></div>
        </form>
      </Card>

      <Card title={t("projectManagement")}>
        {projects.length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>{t("noProjects")}</p>
        ) : (
          <div style={{ display: "grid", gap: 12 }}>
            {projects.map((project) => {
              const id = String(project.id);
              const isActive = String(project.status || "active") === "active";
              const selected = id === activeProjectId;
              return (
                <div key={id} style={{ border: "1px solid var(--border-subtle)", borderRadius: 10, padding: 12, display: "grid", gap: 10 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 10, flexWrap: "wrap" }}>
                    <div style={{ display: "grid", gap: 5 }}>
                      <strong>{String(project.name || "")}</strong>
                      <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
                        <Badge>{String(project.key || "")}</Badge>
                        {selected && <Badge tone="success">{t("activeProject")}</Badge>}
                        {!isActive && <Badge tone="warning">{t("archivedProject")}</Badge>}
                      </div>
                      {project.description ? <span style={{ color: "var(--text-secondary)", fontSize: 13 }}>{String(project.description)}</span> : null}
                    </div>
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                      <Button variant="secondary" disabled={!isActive || selected} onClick={() => onSelectProject(id)}>{t("setActiveProject")}</Button>
                      <Button variant="secondary" onClick={() => beginEdit(project)}>{t("editProject")}</Button>
                    </div>
                  </div>
                  {editingId === id && (
                    <form onSubmit={saveProject} style={{ display: "grid", gap: 8, borderTop: "1px solid var(--border-subtle)", paddingTop: 10 }}>
                      <label>
                        <span>{t("projectName")}</span>
                        <input className="input" required maxLength={200} value={editName} onChange={(e) => setEditName(e.target.value)} />
                      </label>
                      <label>
                        <span>{t("projectDescription")}</span>
                        <textarea className="input" rows={3} maxLength={2000} value={editDescription} onChange={(e) => setEditDescription(e.target.value)} />
                      </label>
                      <div style={{ display: "flex", gap: 8 }}>
                        <Button type="submit">{t("saveProject")}</Button>
                        <Button variant="secondary" type="button" onClick={() => setEditingId("")}>{t("cancel")}</Button>
                      </div>
                    </form>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </Card>
      <p style={{ color: "var(--text-secondary)", fontSize: 12 }}>{activeProjects.length} / {projects.length} {t("activeProject")}</p>
    </div>
  );
}

function PlatformHealthCard() {
  const { t } = useI18n();
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);
  useEffect(() => {
    apiFetch<Record<string, unknown>>("/admin/health").then(setHealth).catch(() => setHealth(null));
  }, []);
  if (!health) return null;
  const tasks = (health.tasks as Record<string, unknown>) || {};
  return (
    <Card title={t("healthTitle")}>
      <p>{t("healthCommit")}: <strong>{String(health.git_commit || "-")}</strong></p>
      <p>{t("healthCompleted24")}: <strong>{String(tasks.completed_24h ?? 0)}</strong> · {t("healthFailed24")}: <strong>{String(tasks.failed_24h ?? 0)}</strong></p>
      <p>{t("healthMessages24")}: <strong>{String(health.messages_24h ?? 0)}</strong> · {t("healthOutbox")}: <strong>{String(health.outbox_pending ?? 0)}</strong></p>
      <p>{t("healthAccounts")}: <strong>{String(health.accounts ?? 0)}</strong></p>
    </Card>
  );
}

function BudgetBar({ label, spend, limit, warn, critical }: { label: string; spend: number; limit: number; warn: number; critical: number }) {
  const pct = limit > 0 ? Math.min(100, (spend / limit) * 100) : 0;
  const color = pct >= critical ? "var(--danger)" : pct >= warn ? "var(--warning)" : "var(--success)";
  return (
    <div style={{ marginBottom: 8 }}>
      <p style={{ margin: "0 0 4px" }}>{label}: <strong>${spend.toFixed(4)}</strong> / ${limit}</p>
      <div style={{ height: 6, borderRadius: 3, background: "var(--border)" }}>
        <div style={{ height: 6, borderRadius: 3, width: pct + "%", background: color, transition: "width .4s" }} />
      </div>
    </div>
  );
}

function LiveBudgetCard({ initial }: { initial: Record<string, unknown> | null }) {
  const { t } = useI18n();
  const [budget, setBudget] = useState<Record<string, unknown> | null>(initial);
  useEffect(() => {
    let alive = true;
    const tick = () => {
      apiFetch<Record<string, unknown>>("/budgets").then((b) => { if (alive) setBudget(b); }).catch(() => {});
    };
    tick();
    const id = setInterval(tick, 30000);
    return () => { alive = false; clearInterval(id); };
  }, []);
  const warn = Number(budget?.warn_threshold_pct ?? 70);
  const critical = Number(budget?.critical_threshold_pct ?? 90);
  return (
    <Card title={t("chartUsageTitle")}>
      <BudgetBar label={t("dailySpend")} spend={Number(budget?.daily_spend_usd ?? 0)} limit={Number(budget?.daily_limit_usd ?? 10)} warn={warn} critical={critical} />
      <BudgetBar label={t("monthlySpend")} spend={Number(budget?.monthly_spend_usd ?? 0)} limit={Number(budget?.monthly_limit_usd ?? 200)} warn={warn} critical={critical} />
      <p style={{ color: "var(--success)", fontSize: 11, margin: 0 }}>● {t("liveNow")}</p>
    </Card>
  );
}

function relativeTime(iso: unknown, t: (key: TranslationKey) => string, lang: string): string {
  const ms = Date.now() - new Date(String(iso || "")).getTime();
  if (!Number.isFinite(ms)) return "";
  const minutes = Math.max(0, Math.floor(ms / 60000));
  if (minutes < 60) return t("agoMinutes").replace("{n}", String(minutes));
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return t("agoHours").replace("{n}", String(hours));
  return new Date(String(iso)).toLocaleDateString(lang === "ar" ? "ar" : "en", { month: "short", day: "numeric" });
}

function PendingApprovalsCard({
  approvals,
  onReload,
  onGoToApprovals,
}: {
  approvals: Record<string, unknown>[];
  onReload: () => Promise<void>;
  onGoToApprovals: () => void;
}) {
  const { t, lang } = useI18n();
  const [pendingAction, setPendingAction] = useState<{ id: string; decision: "approved" | "rejected" } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const pending = approvals.filter((a) => a.status === "pending");
  return (
    <Card
      title={t("approvalsForYou")}
      actions={pending.length > 0 ? <button type="button" className="link-btn" onClick={onGoToApprovals}>{t("viewAll")}</button> : undefined}
    >
      {error && <StateBanner tone="error" message={error} />}
      {pending.length === 0 ? (
        <p className="muted-text">{t("noPendingApprovals")}</p>
      ) : (
        pending.slice(0, 3).map((a) => (
          <div key={String(a.id)} className="approval-row">
            <div className="approval-info">
              <strong>{String(a.action_type)}</strong>
              <Badge tone="warning">{String(a.risk_level)}</Badge>
              <span className="muted-text small">{relativeTime(a.created_at, t, lang)}</span>
            </div>
            <div className="approval-actions">
              <Button className="btn btn-primary btn-mini" onClick={() => setPendingAction({ id: String(a.id), decision: "approved" })}>{t("approve")}</Button>
              <Button variant="secondary" className="btn btn-secondary btn-mini" onClick={() => setPendingAction({ id: String(a.id), decision: "rejected" })}>{t("reject")}</Button>
            </div>
          </div>
        ))
      )}
      <ConfirmDialog
        open={pendingAction !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmApprovalMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setPendingAction(null)}
        onConfirm={async () => {
          if (!pendingAction) return;
          const action = pendingAction;
          setPendingAction(null);
          setError(null);
          try {
            await apiFetch(`/approvals/${action.id}/decision`, {
              method: "POST",
              body: JSON.stringify({ decision: action.decision, reason: action.decision }),
            });
            await onReload();
          } catch (err) {
            setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
          }
        }}
      />
    </Card>
  );
}

function RecentActivityCard({ audits }: { audits: Record<string, unknown>[] }) {
  const { t, lang } = useI18n();
  const rows = audits.slice(0, 4);
  return (
    <Card title={t("recentActivity")}>
      {rows.length === 0 ? (
        <p className="muted-text">{t("emptyState")}</p>
      ) : (
        rows.map((row) => {
          const outcome = String(row.outcome || "");
          const tone = outcome === "success" ? "var(--success)" : outcome === "failure" || outcome === "failed" || outcome === "denied" ? "var(--danger)" : "var(--warning)";
          return (
            <div key={String(row.id)} className="activity-row">
              <span className="activity-dot" style={{ background: tone }} aria-hidden="true" />
              <span className="activity-text">{String(row.action || "")} · {String(row.resource_type || "")}</span>
              <span className="muted-text small">{relativeTime(row.occurred_at, t, lang)}</span>
            </div>
          );
        })
      )}
    </Card>
  );
}

export function DashboardScreen({
  projects,
  agents,
  tasks,
  approvals,
  budget,
  audits,
  onReload,
  onGoToApprovals,
}: {
  projects: Record<string, unknown>[];
  agents: Record<string, unknown>[];
  tasks: Record<string, unknown>[];
  approvals: Record<string, unknown>[];
  budget: Record<string, unknown> | null;
  audits: Record<string, unknown>[];
  onReload: () => Promise<void>;
  onGoToApprovals: () => void;
}) {
  const { t } = useI18n();
  const statusCounts = tasks.reduce<Record<string, number>>((acc, item) => {
    const st = String(item.status || "unknown");
    acc[st] = (acc[st] || 0) + 1;
    return acc;
  }, {});

  const chartItems = Object.entries(statusCounts).map(([label, value]) => ({ label, value }));
  const pendingCount = approvals.filter((a) => a.status === "pending").length;

  return (
    <div className="dashboard">
      <div className="grid-cards kpi-grid">
        <Card title={t("kpiProjects")}><strong className="kpi-value">{projects.length}</strong></Card>
        <Card title={t("kpiAgents")}><strong className="kpi-value">{agents.length}</strong></Card>
        <Card title={t("kpiTasks")}><strong className="kpi-value">{tasks.length}</strong></Card>
        <Card title={t("kpiApprovals")}>
          <strong className="kpi-value" style={pendingCount > 0 ? { color: "var(--warning)" } : undefined}>{pendingCount}</strong>
        </Card>
      </div>
      <PendingApprovalsCard approvals={approvals} onReload={onReload} onGoToApprovals={onGoToApprovals} />
      <div className="dashboard-grid">
        <Card title={t("chartTasksTitle")}>
          {chartItems.length === 0 ? <p className="muted-text">{t("emptyState")}</p> : <MiniBarChart items={chartItems} />}
        </Card>
        <div className="dashboard-stack">
          <LiveBudgetCard initial={budget} />
          <PlatformHealthCard />
        </div>
      </div>
      <RecentActivityCard audits={audits} />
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
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [renaming, setRenaming] = useState(false);
  const [renameValue, setRenameValue] = useState("");

  useEffect(() => {
    setSelectedId("");
    setRenaming(false);
    setMessages([]);
    setError(null);
    setConfirmDeleteId(null);
  }, [projectId]);

  async function selectConv(id: string) {
    setSelectedId(id);
    setRenaming(false);
    const res = await apiFetch<ApiList>(`/conversations/${id}/messages`);
    setMessages(res.items);
  }

  async function handleCreateConv(e: React.FormEvent) {
    e.preventDefault();
    if (!projectId) return;
    setError(null);
    try {
      // The title is optional: when empty the server keeps the default and the AI names the chat after the first exchange.
      const created = await apiFetch<{ id: string }>("/conversations", {
        method: "POST",
        body: JSON.stringify(title.trim() ? { project_id: projectId, title: title.trim() } : { project_id: projectId }),
      });
      setTitle("");
      await onReload();
      await selectConv(created.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  async function handleDeleteConv() {
    if (!confirmDeleteId) return;
    setError(null);
    try {
      await apiFetch(`/conversations/${confirmDeleteId}`, { method: "DELETE" });
      if (selectedId === confirmDeleteId) {
        setSelectedId("");
        setMessages([]);
      }
      setConfirmDeleteId(null);
      await onReload();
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
    await onReload(); // picks up an AI-generated title after the first exchange
  }

  async function handleRename(e: React.FormEvent) {
    e.preventDefault();
    const next = renameValue.trim();
    if (!selectedId || !next) return;
    setError(null);
    try {
      await apiFetch(`/conversations/${selectedId}`, { method: "PATCH", body: JSON.stringify({ title: next }) });
      setRenaming(false);
      await onReload();
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {error && <StateBanner tone="error" message={error} />}
      {!projectId && <StateBanner tone="info" message={t("selectProjectFirst")} />}
      <Card title={t("navConversations")}>
        <form onSubmit={handleCreateConv} style={{ display: "flex", gap: 8, marginBottom: 14 }}>
          <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder={t("newConvTitle")} disabled={!projectId} />
          <Button type="submit" disabled={!projectId}>{t("create")}</Button>
        </form>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
          {conversations.map((c) => (
            <span key={String(c.id)} style={{ display: "inline-flex", gap: 4 }}>
              <Button
                variant={selectedId === String(c.id) ? "primary" : "secondary"}
                onClick={() => selectConv(String(c.id))}
              >
                {String(c.title)}
              </Button>
              <Button variant="danger" onClick={() => setConfirmDeleteId(String(c.id))} title={t("delete")}>×</Button>
            </span>
          ))}
        </div>
        {selectedId && (
          <div>
            {renaming ? (
              <form onSubmit={handleRename} style={{ display: "flex", gap: 8, marginBottom: 12 }}>
                <input className="input" dir="auto" value={renameValue} onChange={(e) => setRenameValue(e.target.value)} maxLength={200} aria-label={t("renameConv")} />
                <Button type="submit" disabled={!renameValue.trim()}>{t("save")}</Button>
                <Button type="button" variant="secondary" onClick={() => setRenaming(false)}>{t("cancel")}</Button>
              </form>
            ) : (
              <div style={{ marginBottom: 12 }}>
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => {
                    setRenameValue(String(conversations.find((c) => String(c.id) === selectedId)?.title || ""));
                    setRenaming(true);
                  }}
                >
                  ✎ {t("renameConv")}
                </Button>
              </div>
            )}
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 12, maxHeight: 320, overflowY: "auto" }}>
              {messages.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : messages.map((m) => (
                <div key={String(m.id)} style={{ background: "var(--bg-elevated)", padding: 10, borderRadius: 8 }}>
                  <Badge>{m.sender_type === "user" ? t("senderYou") : t("senderA30")}</Badge> <span dir="auto" style={{ marginInlineStart: 8, whiteSpace: "pre-wrap" }}>{String(m.content)}</span>
                  {(() => {
                    const atts = Array.isArray(m.attachments) ? (m.attachments as Record<string, unknown>[]) : [];
                    const sources = atts.filter((a) => a && a.type === "grounding_source");
                    if (sources.length === 0) return null;
                    return (
                      <div style={{ marginTop: 6, display: "flex", gap: 4, flexWrap: "wrap" }}>
                        {sources.map((s, i) => (
                          <Badge key={i}>{s.kind === "document" ? t("sourceDoc") : t("sourceMemory")}: {String(s.label)}</Badge>
                        ))}
                      </div>
                    );
                  })()}
                </div>
              ))}
            </div>
            <form onSubmit={handleSend} style={{ display: "flex", gap: 8 }}>
              <input className="input" dir="auto" value={content} onChange={(e) => setContent(e.target.value)} placeholder={t("messagePlaceholder")} />
              <Button type="submit">{t("send")}</Button>
            </form>
          </div>
        )}
        <ConfirmDialog
          open={confirmDeleteId !== null}
          title={t("confirmSensitiveTitle")}
          message={t("confirmDeleteMsg")}
          confirmLabel={t("confirm")}
          cancelLabel={t("cancel")}
          onCancel={() => setConfirmDeleteId(null)}
          onConfirm={handleDeleteConv}
        />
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
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const TERMINAL = ["completed", "failed", "cancelled", "expired"];
  const hasActive = tasks.some((tk) => !TERMINAL.includes(String(tk.status)));

  useEffect(() => {
    if (!hasActive) return;
    const timer = setInterval(() => {
      void onReload();
    }, 3000);
    return () => clearInterval(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [hasActive]);

  function taskResultView(tk: Record<string, unknown>) {
    const res = (tk.result && typeof tk.result === "object" ? tk.result : null) as Record<string, unknown> | null;
    const err = (tk.error_detail && typeof tk.error_detail === "object" ? tk.error_detail : null) as Record<string, unknown> | null;
    if (!res && !err) return <span style={{ color: "var(--text-secondary)" }}>{t("taskNoResult")}</span>;
    const steps = res && Array.isArray(res.steps) ? (res.steps as Record<string, unknown>[]) : [];
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 8, padding: "10px 4px" }}>
        {res && Boolean(res.summary) && (
          <div style={{ background: "var(--bg-elevated)", padding: 10, borderRadius: 8, whiteSpace: "pre-wrap" }}>{String(res.summary)}</div>
        )}
        {res && (
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {Boolean(res.model) && <Badge>{String(res.model)}</Badge>}
            {Boolean(res.agent_key) && <Badge>{String(res.agent_key)}</Badge>}
            {typeof res.tokens_used === "number" && <Badge>{String(res.tokens_used)} tokens</Badge>}
          </div>
        )}
        {steps.length > 0 && (
          <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
            {steps.map((st, i) => (
              <div key={i} style={{ fontSize: 12, color: "var(--text-secondary)" }}>
                {String(st.step_id)}: {String(st.tool)} - {st.ok ? "ok" : "failed"}
              </div>
            ))}
          </div>
        )}
        {err && (
          <div style={{ background: "var(--bg-elevated)", padding: 10, borderRadius: 8, color: "var(--danger)", whiteSpace: "pre-wrap" }}>
            {String(err.reason || err.error || JSON.stringify(err))}
          </div>
        )}
      </div>
    );
  }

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
      {!projectId && <StateBanner tone="info" message={t("selectProjectFirst")} />}
      <Card title={t("navTasks")}>
        <form onSubmit={handlePlan} style={{ display: "flex", gap: 8, marginBottom: 10 }}>
          <input className="input" value={prompt} onChange={(e) => setPrompt(e.target.value)} placeholder={t("promptPlaceholder")} disabled={!projectId} />
          <Button type="submit" disabled={!projectId}>{t("planAndRun")}</Button>
        </form>
        <form onSubmit={handleManualCreate} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
          <input className="input" value={manualTitle} onChange={(e) => setManualTitle(e.target.value)} placeholder={t("manualTaskPlaceholder")} disabled={!projectId} />
          <Button variant="secondary" type="submit" disabled={!projectId}>{t("create")}</Button>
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
              {tasks.map((tk) => {
                const expanded = expandedId === String(tk.id);
                return (
                  <React.Fragment key={String(tk.id)}>
                    <tr onClick={() => setExpandedId(expanded ? null : String(tk.id))} style={{ cursor: "pointer" }}>
                      <td data-label="Title">{String(tk.title)}</td>
                      <td data-label="Type"><Badge>{String(tk.task_type)}</Badge></td>
                      <td data-label="Status"><Badge tone={tk.status === "completed" ? "success" : tk.status === "failed" ? "danger" : "warning"}>{String(tk.status)}</Badge></td>
                      <td data-label="Actions">
                        {!TERMINAL.includes(String(tk.status)) && (
                          <Button variant="danger" onClick={(e) => { e.stopPropagation(); setCancelTarget(String(tk.id)); }}>{t("cancel")}</Button>
                        )}
                        {["failed", "expired", "cancelled"].includes(String(tk.status)) && (
                          <Button variant="secondary" onClick={async (e) => { e.stopPropagation(); setError(null); try { await apiFetch(`/tasks/${tk.id}/retry`, { method: "POST" }); await onReload(); } catch (err) { setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR")); } }}>{t("taskRetry")}</Button>
                        )}
                      </td>
                    </tr>
                    {expanded && (
                      <tr>
                        <td colSpan={4}>{taskResultView(tk)}</td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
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
