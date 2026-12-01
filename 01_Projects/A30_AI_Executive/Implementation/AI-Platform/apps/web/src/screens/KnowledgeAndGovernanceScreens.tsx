import React, { useEffect, useState } from "react";
import { apiFetch, ApiList } from "../api/client";
import { Badge, Button, Card, ConfirmDialog, StateBanner } from "../components/ui";
import { useI18n } from "../i18n/I18nContext";

export function MemoryScreen({
  projectId,
  memories,
  onReload,
}: {
  projectId: string;
  memories: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [subject, setSubject] = useState("");
  const [category, setCategory] = useState("fact");
  const [content, setContent] = useState("");
  const [deleteId, setDeleteId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setSubject("");
    setContent("");
    setDeleteId(null);
    setError(null);
  }, [projectId]);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    if (!projectId || !subject.trim() || !content.trim()) return;
    setError(null);
    try {
      const created = await apiFetch<{ id: string }>("/memory/items", {
        method: "POST",
        headers: { "Idempotency-Key": crypto.randomUUID() },
        body: JSON.stringify({ project_id: projectId, subject: subject.trim(), memory_type: "semantic", category, content: content.trim(), source: "web_ui" }),
      });
      await apiFetch(`/memory/items/${created.id}/approve`, { method: "POST", body: JSON.stringify({ decision: "active" }) });
      setSubject("");
      setContent("");
      await onReload();
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  return (
    <div style={{ display: "grid", gap: 12 }}>
      {error && <StateBanner tone="error" message={error} />}
      {!projectId && <StateBanner tone="info" message={t("selectProjectFirst")} />}
      <Card title={t("navMemory")}>
      <form onSubmit={handleSave} style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}>
        <input className="input" style={{ flex: "1 1 160px" }} value={subject} disabled={!projectId} onChange={(e) => setSubject(e.target.value)} placeholder="Subject" />
        <select className="select" style={{ flex: "0 0 150px" }} value={category} disabled={!projectId} onChange={(e) => setCategory(e.target.value)}>
          <option value="fact">fact</option>
          <option value="preference">preference</option>
          <option value="project_context">project_context</option>
          <option value="instruction">instruction</option>
          <option value="reference">reference</option>
        </select>
        <input className="input" style={{ flex: "2 1 240px" }} value={content} disabled={!projectId} onChange={(e) => setContent(e.target.value)} placeholder="Content" />
        <Button type="submit" disabled={!projectId}>{t("save")}</Button>
      </form>
      {memories.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : memories.map((m) => (
        <div key={String(m.id)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
          <div>
            <strong>{String(m.subject)}</strong> <Badge>{String(m.category || m.memory_type)}</Badge>
            <div style={{ color: "var(--text-secondary)", fontSize: 13 }}>{String(m.content)}</div>
          </div>
          <Button variant="danger" onClick={() => setDeleteId(String(m.id))}>{t("delete")}</Button>
        </div>
      ))}
      <ConfirmDialog
        open={deleteId !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmDeleteMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setDeleteId(null)}
        onConfirm={async () => {
          if (deleteId) {
            await apiFetch(`/memory/items/${deleteId}`, { method: "DELETE" });
            setDeleteId(null);
            await onReload();
          }
        }}
      />
      </Card>
    </div>
  );
}

export function KnowledgeScreen({
  projectId,
  documents,
  onReload,
}: {
  projectId: string;
  documents: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Record<string, unknown>[]>([]);
  const [deleteDocId, setDeleteDocId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setResults([]);
    setQuery("");
    setDeleteDocId(null);
    setError(null);
  }, [projectId]);

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !projectId) return;
    setError(null);
    try {
      const buf = await file.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let bin = "";
      for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
      const b64 = btoa(bin);
      await apiFetch("/documents/upload", {
        method: "POST",
        body: JSON.stringify({
          project_id: projectId,
          filename: file.name,
          mime_type: file.type || "text/plain",
          content_base64: b64,
        }),
      });
      await onReload();
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errVALIDATION_ERROR"));
    }
  }

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!projectId) return;
    setError(null);
    try {
      const res = await apiFetch<ApiList>(`/knowledge/search?query=${encodeURIComponent(query)}&project_id=${encodeURIComponent(projectId)}`);
      setResults(res.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : t("errINTERNAL_ERROR"));
    }
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {error && <StateBanner tone="error" message={error} />}
      {!projectId && <StateBanner tone="info" message={t("selectProjectFirst")} />}
      <Card title={t("navKnowledge")}>
        <div style={{ marginBottom: 14 }}>
          <label style={{ display: "block", marginBottom: 6 }}>{t("uploadDocTitle")}</label>
          <input type="file" onChange={handleFileUpload} disabled={!projectId} />
        </div>
        <form onSubmit={handleSearch} style={{ display: "flex", gap: 8, marginBottom: 14 }}>
          <input className="input" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t("search")} disabled={!projectId} />
          <Button type="submit" disabled={!projectId}>{t("search")}</Button>
        </form>
        {results.map((r, idx) => (
          <div key={idx} style={{ background: "var(--bg-elevated)", padding: 10, borderRadius: 8, marginBottom: 8 }}>
            <Badge>{String(r.source_type)}</Badge> <Badge tone="warning">{t("untrustedBadge")}</Badge>
            <strong style={{ marginInlineStart: 8 }}>{String(r.filename || r.subject || "")}</strong>
            <div style={{ color: "var(--text-secondary)", fontSize: 13 }}>{String(r.snippet)}</div>
          </div>
        ))}
        {documents.map((d) => (
          <div key={String(d.id)} style={{ display: "flex", justifyContent: "space-between", padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
            <span><strong>{String(d.filename)}</strong> — <Badge>{String(d.status)} ({String(d.progress_pct ?? 0)}%)</Badge></span>
            <Button variant="danger" onClick={() => setDeleteDocId(String(d.id))}>{t("delete")}</Button>
          </div>
        ))}
      </Card>
      <ConfirmDialog
        open={deleteDocId !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmDeleteMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setDeleteDocId(null)}
        onConfirm={async () => {
          if (deleteDocId) {
            await apiFetch(`/documents/${deleteDocId}`, { method: "DELETE" });
            setDeleteDocId(null);
            await onReload();
          }
        }}
      />
    </div>
  );
}

export function ToolsAndApprovalsScreen({
  tools,
  approvals,
  onReload,
}: {
  tools: Record<string, unknown>[];
  approvals: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [pendingAction, setPendingAction] = useState<{ id: string; decision: "approved" | "rejected" } | null>(null);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <Card title={t("kpiApprovals")}>
        {approvals.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : approvals.map((a) => (
          <div key={String(a.id)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
            <div>
              <strong>{String(a.action_type)}</strong> <Badge tone="warning">{String(a.risk_level)}</Badge> <Badge>{String(a.status)}</Badge>
            </div>
            {a.status === "pending" && (
              <div style={{ display: "flex", gap: 8 }}>
                <Button onClick={() => setPendingAction({ id: String(a.id), decision: "approved" })}>{t("approve")}</Button>
                <Button variant="danger" onClick={() => setPendingAction({ id: String(a.id), decision: "rejected" })}>{t("reject")}</Button>
              </div>
            )}
          </div>
        ))}
      </Card>
      <Card title={t("navToolsApprovals")}>
        <div className="grid-cards">
          {tools.map((tl) => (
            <div key={String(tl.name)} style={{ background: "var(--bg-elevated)", padding: 12, borderRadius: 8 }}>
              <strong>{String(tl.name)}</strong>{" "}
              <Badge tone={tl.side_effect ? "danger" : "success"}>{tl.side_effect ? "side-effect" : "read-only"}</Badge>
              <p style={{ fontSize: 13, color: "var(--text-secondary)" }}>{String(tl.description)}</p>
            </div>
          ))}
        </div>
      </Card>
      <ConfirmDialog
        open={pendingAction !== null}
        title={t("confirmSensitiveTitle")}
        message={t("confirmApprovalMsg")}
        confirmLabel={t("confirm")}
        cancelLabel={t("cancel")}
        onCancel={() => setPendingAction(null)}
        onConfirm={async () => {
          if (pendingAction) {
            await apiFetch(`/approvals/${pendingAction.id}/decision`, {
              method: "POST",
              body: JSON.stringify({ decision: pendingAction.decision, reason: pendingAction.decision }),
            });
            setPendingAction(null);
            await onReload();
          }
        }}
      />
    </div>
  );
}

export function BudgetsUsageScreen({
  budget,
  usage,
  onReload,
}: {
  budget: Record<string, unknown> | null;
  usage: Record<string, unknown>[];
  onReload: () => Promise<void>;
}) {
  const { t } = useI18n();
  const [daily, setDaily] = useState(String(budget?.daily_limit_usd ?? "10"));
  const [monthly, setMonthly] = useState(String(budget?.monthly_limit_usd ?? "200"));

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    await apiFetch("/budgets", {
      method: "PUT",
      body: JSON.stringify({ daily_limit_usd: Number(daily), monthly_limit_usd: Number(monthly) }),
    });
    await onReload();
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <Card title={t("navBudgets")}>
        <form onSubmit={handleSave} style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
          <label style={{ flex: "1 1 160px" }}>
            <span>{t("dailyLimit")}</span>
            <input className="input" dir="ltr" type="number" step="0.1" value={daily} onChange={(e) => setDaily(e.target.value)} />
          </label>
          <label style={{ flex: "1 1 160px" }}>
            <span>{t("monthlyLimit")}</span>
            <input className="input" dir="ltr" type="number" step="1" value={monthly} onChange={(e) => setMonthly(e.target.value)} />
          </label>
          <div style={{ alignSelf: "flex-end" }}><Button type="submit">{t("save")}</Button></div>
        </form>
        <div className="table-wrap">
          <table className="data-table">
            <thead><tr><th>Provider</th><th>Model</th><th>Tokens In/Out</th><th>Cost (USD)</th></tr></thead>
            <tbody>
              {usage.map((u) => (
                <tr key={String(u.id)}>
                  <td data-label="Provider">{String(u.provider)}</td>
                  <td data-label="Model">{String(u.model)}</td>
                  <td data-label="Tokens">{String(u.tokens_in)} / {String(u.tokens_out)}</td>
                  <td data-label="Cost">${String(u.cost_usd)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}

export function AuditAndAdminScreens({
  mode,
  audits,
  notifications,
  devices,
  integrations,
  skills,
  me,
  onReload,
}: {
  mode: "audit" | "notifications" | "admin" | "account" | "preferences";
  audits: Record<string, unknown>[];
  notifications: Record<string, unknown>[];
  devices: Record<string, unknown>[];
  integrations: Record<string, unknown>[];
  skills: Record<string, unknown>[];
  me: Record<string, unknown> | null;
  onReload: () => Promise<void>;
}) {
  const { t, lang, setLang, theme, setTheme } = useI18n();
  const getNotificationCopy = (notificationType: string, fallbackTitle: string, fallbackBody: string) => {
    if (lang !== "ar") return { title: fallbackTitle, body: fallbackBody };
    const titleKeys: Record<string, string> = {
      "task.created.v1": "notificationTaskCreated",
      "task.planned.v1": "notificationTaskPlanned",
      "task.completed.v1": "notificationTaskCompleted",
      "task.failed.v1": "notificationTaskFailed",
      "task.cancelled.v1": "notificationTaskCancelled",
      "task.expired.v1": "notificationTaskExpired",
      "approval.requested.v1": "notificationApprovalRequested",
      "approval.decided.v1": "notificationApprovalDecided",
      "agent.state_changed.v1": "notificationAgentStateChanged",
      "memory.candidate_created.v1": "notificationMemoryCandidateCreated",
    };
    const titleKey = titleKeys[notificationType];
    if (!titleKey) return { title: fallbackTitle, body: fallbackBody };
    const titles: Record<string, string> = {
      "task.created.v1": t("notificationTaskCreated"),
      "task.planned.v1": t("notificationTaskPlanned"),
      "task.completed.v1": t("notificationTaskCompleted"),
      "task.failed.v1": t("notificationTaskFailed"),
      "task.cancelled.v1": t("notificationTaskCancelled"),
      "task.expired.v1": t("notificationTaskExpired"),
      "approval.requested.v1": t("notificationApprovalRequested"),
      "approval.decided.v1": t("notificationApprovalDecided"),
      "agent.state_changed.v1": t("notificationAgentStateChanged"),
      "memory.candidate_created.v1": t("notificationMemoryCandidateCreated"),
    };
    return { title: titles[notificationType] ?? fallbackTitle, body: t("notificationOpenRelatedItem") };
  };
  const [deviceName, setDeviceName] = useState("");
  const [deviceModel, setDeviceModel] = useState("SM-A305F");

  if (mode === "audit") {
    return (
      <Card title={t("navAudit")}>
        <div className="table-wrap">
          <table className="data-table">
            <thead><tr><th>Action</th><th>Resource</th><th>Outcome</th><th>Time</th></tr></thead>
            <tbody>
              {audits.map((a) => (
                <tr key={String(a.id)}>
                  <td data-label="Action">{String(a.action)}</td>
                  <td data-label="Resource">{String(a.resource_type)}</td>
                  <td data-label="Outcome"><Badge>{String(a.outcome)}</Badge></td>
                  <td data-label="Time" dir="ltr">{String(a.occurred_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    );
  }

  if (mode === "notifications") {
    return (
      <Card title={t("navNotifications")}>
        {notifications.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>{t("emptyState")}</p> : notifications.map((n) => {
          const copy = getNotificationCopy(String(n.notification_type ?? ""), String(n.title), String(n.body));
          return (
            <div key={String(n.id)} style={{ display: "flex", justifyContent: "space-between", padding: 10, borderBottom: "1px solid var(--border-subtle)" }}>
              <div><strong>{copy.title}</strong> — {copy.body}</div>
              {!n.read_at && (
                <Button variant="secondary" onClick={async () => { await apiFetch(`/notifications/${n.id}/read`, { method: "POST" }); await onReload(); }}>
                  {t("markRead")}
                </Button>
              )}
            </div>
          );
        })}
      </Card>
    );
  }

  if (mode === "admin") {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        <Card title={t("enrollDevice")}>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!deviceName.trim()) return;
              await apiFetch("/devices/enroll", {
                method: "POST",
                body: JSON.stringify({ platform: "android", device_name: deviceName.trim(), model: deviceModel, os_version: "11" }),
              });
              setDeviceName("");
              await onReload();
            }}
            style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}
          >
            <input className="input" style={{ flex: "1 1 180px" }} value={deviceName} onChange={(e) => setDeviceName(e.target.value)} placeholder={t("deviceName")} />
            <input className="input" style={{ flex: "1 1 140px" }} value={deviceModel} onChange={(e) => setDeviceModel(e.target.value)} placeholder={t("deviceModel")} />
            <Button type="submit">{t("create")}</Button>
          </form>
          {devices.map((d) => (
            <div key={String(d.id)} style={{ padding: 8, borderBottom: "1px solid var(--border-subtle)" }}>
              <strong>{String(d.device_name)}</strong> ({String(d.model)} / {String(d.platform)})
            </div>
          ))}
        </Card>
        <Card title={`Integrations (${integrations.length}) & Skills (${skills.length})`}>
          {integrations.map((i) => <div key={String(i.id)}><Badge>{String(i.provider)}</Badge> {String(i.name)}</div>)}
          {skills.map((s) => (
            <div key={String(s.id)} style={{ display: "flex", justifyContent: "space-between", padding: 8 }}>
              <span>{String(s.name)} v{String(s.version)} — <Badge>{String(s.approval_status)}</Badge></span>
              {s.approval_status !== "approved" && (
                <Button variant="secondary" onClick={async () => { await apiFetch(`/skills/${s.id}/activate`, { method: "POST" }); await onReload(); }}>
                  {t("activateSkill")}
                </Button>
              )}
            </div>
          ))}
        </Card>
      </div>
    );
  }

  if (mode === "account") {
    const user = (me?.user as Record<string, unknown> | undefined) || {};
    return (
      <Card title={t("navAccount")}>
        <p>{t("email")}: <strong dir="ltr">{String(user.email || "")}</strong></p>
        <p>{t("displayName")}: <strong>{String(user.display_name || "")}</strong></p>
        <p>{t("workspaceName")}: <strong dir="ltr">{String(me?.active_tenant_id || "")}</strong></p>
      </Card>
    );
  }

  return (
    <Card title={t("navPreferences")}>
      <div style={{ display: "flex", flexDirection: "column", gap: 14, maxWidth: 360 }}>
        <label>
          <span>{t("languageLabel")}</span>
          <select className="select" value={lang} onChange={(e) => setLang(e.target.value as "ar" | "en")}>
            <option value="ar">{t("langArabic")}</option>
            <option value="en">{t("langEnglish")}</option>
          </select>
        </label>
        <label>
          <span>{t("themeLabel")}</span>
          <select className="select" value={theme} onChange={(e) => setTheme(e.target.value as "dark" | "light")}>
            <option value="dark">{t("themeDark")}</option>
            <option value="light">{t("themeLight")}</option>
          </select>
        </label>
      </div>
    </Card>
  );
}
