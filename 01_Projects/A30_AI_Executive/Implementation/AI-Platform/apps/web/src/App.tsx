import React, { useCallback, useEffect, useState } from "react";
import { apiFetch, ApiList, clearAuthTokens } from "./api/client";
import { Button, StateBanner } from "./components/ui";
import { I18nProvider, useI18n } from "./i18n/I18nContext";
import { AuthScreen } from "./screens/AuthScreen";
import { AgentsScreen, ConversationsScreen, DashboardScreen, ProjectsScreen, TasksScreen } from "./screens/CoreScreens";
import {
  AuditAndAdminScreens,
  BudgetsUsageScreen,
  KnowledgeScreen,
  MemoryScreen,
  ToolsAndApprovalsScreen,
} from "./screens/KnowledgeAndGovernanceScreens";
import { SocSecurityScreen } from "./screens/SocSecurityScreen";
import { AdminSecurityPanels } from "./admin/security";
import { TranslationKey } from "./i18n/translations";
import { captureEvent, identifyUser, resetAnalytics } from "./analytics";

type ScreenId =
  | "dashboard"
  | "projects"
  | "conversations"
  | "tasks"
  | "agents"
  | "memory"
  | "knowledge"
  | "toolsApprovals"
  | "budgets"
  | "audit"
  | "notifications"
  | "admin"
  | "account"
  | "soc"
  | "preferences";

function DashboardApp() {
  const { t, lang, setLang, theme, setTheme } = useI18n();
  const [authenticated, setAuthenticated] = useState(false);
  const [checkingSession, setCheckingSession] = useState(true);
  const [screen, setScreen] = useState<ScreenId>("dashboard");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [me, setMe] = useState<Record<string, unknown> | null>(null);
  const [projects, setProjects] = useState<Record<string, unknown>[]>([]);
  const [activeProjectId, setActiveProjectId] = useState("");
  const [conversations, setConversations] = useState<Record<string, unknown>[]>([]);
  const [tasks, setTasks] = useState<Record<string, unknown>[]>([]);
  const [agentCatalog, setAgentCatalog] = useState<Record<string, unknown>[]>([]);
  const [agentInstances, setAgentInstances] = useState<Record<string, unknown>[]>([]);
  const [memories, setMemories] = useState<Record<string, unknown>[]>([]);
  const [documents, setDocuments] = useState<Record<string, unknown>[]>([]);
  const [tools, setTools] = useState<Record<string, unknown>[]>([]);
  const [approvals, setApprovals] = useState<Record<string, unknown>[]>([]);
  const [budget, setBudget] = useState<Record<string, unknown> | null>(null);
  const [usage, setUsage] = useState<Record<string, unknown>[]>([]);
  const [audits, setAudits] = useState<Record<string, unknown>[]>([]);
  const [notifications, setNotifications] = useState<Record<string, unknown>[]>([]);
  const [devices, setDevices] = useState<Record<string, unknown>[]>([]);
  const [integrations, setIntegrations] = useState<Record<string, unknown>[]>([]);
  const [skills, setSkills] = useState<Record<string, unknown>[]>([]);
  const [socAssets, setSocAssets] = useState<Record<string, unknown>[]>([]);
  const [socEvents, setSocEvents] = useState<Record<string, unknown>[]>([]);
  const [socRules, setSocRules] = useState<Record<string, unknown>[]>([]);
  const [socIncidents, setSocIncidents] = useState<Record<string, unknown>[]>([]);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [meRes, p, c, tk, cat, inst, mem, doc, tl, ap, bdg, usg, au, ntf, dev, intg, sk, sAs, sEv, sRu, sIn] = await Promise.all([
        apiFetch<Record<string, unknown>>("/me"),
        apiFetch<ApiList>("/projects"),
        apiFetch<ApiList>("/conversations"),
        apiFetch<ApiList>("/tasks"),
        apiFetch<ApiList>("/agents/catalog"),
        apiFetch<ApiList>("/agents/instances"),
        apiFetch<ApiList>("/memory/search"),
        apiFetch<ApiList>("/documents"),
        apiFetch<ApiList>("/tools"),
        apiFetch<ApiList>("/approvals"),
        apiFetch<Record<string, unknown>>("/budgets"),
        apiFetch<ApiList>("/usage"),
        apiFetch<ApiList>("/audit/events").catch(() => ({ items: [] })),
        apiFetch<ApiList>("/notifications"),
        apiFetch<ApiList>("/devices"),
        apiFetch<ApiList>("/integrations").catch(() => ({ items: [] })),
        apiFetch<ApiList>("/skills"),
        apiFetch<ApiList>("/soc/assets").catch(() => ({ items: [] })),
        apiFetch<ApiList>("/soc/events").catch(() => ({ items: [] })),
        apiFetch<ApiList>("/soc/rules").catch(() => ({ items: [] })),
        apiFetch<ApiList>("/soc/incidents").catch(() => ({ items: [] })),
      ]);
      setMe(meRes);
      const currentUser = meRes.user as Record<string, unknown> | undefined;
      if (typeof currentUser?.id === "string") identifyUser(currentUser.id);
      setProjects(p.items);
      setConversations(c.items);
      setTasks(tk.items);
      setAgentCatalog(cat.items);
      setAgentInstances(inst.items);
      setMemories(mem.items);
      setDocuments(doc.items);
      setTools(tl.items);
      setApprovals(ap.items);
      setBudget(bdg);
      setUsage(usg.items);
      setAudits(au.items);
      setNotifications(ntf.items);
      setDevices(dev.items);
      setIntegrations(intg.items);
      setSkills(sk.items);
      setSocAssets(sAs.items);
      setSocEvents(sEv.items);
      setSocRules(sRu.items);
      setSocIncidents(sIn.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : t("offlineRetry"));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    (async () => {
      try {
        await apiFetch("/me");
        setAuthenticated(true);
      } catch {
        setAuthenticated(false);
      } finally {
        setCheckingSession(false);
      }
    })();
  }, []);

  useEffect(() => {
    if (authenticated) {
      loadAll();
    }
  }, [authenticated, loadAll]);

  useEffect(() => {
    const currentIsActive = projects.some(
      (project) => String(project.id) === activeProjectId && String(project.status || "active") === "active",
    );
    if (!currentIsActive) {
      const firstActive = projects.find((project) => String(project.status || "active") === "active");
      setActiveProjectId(firstActive ? String(firstActive.id) : "");
    }
  }, [projects, activeProjectId]);

  useEffect(() => {
    if (authenticated) captureEvent("app_screen_viewed", { screen });
  }, [authenticated, screen]);

  async function handleLogout() {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } finally {
      clearAuthTokens();
      resetAnalytics();
      setMe(null);
      setAuthenticated(false);
    }
  }

  if (checkingSession) {
    return (
      <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <p style={{ color: "var(--text-secondary)" }}>{t("loadingSession")}</p>
      </div>
    );
  }

  if (!authenticated) {
    return <AuthScreen onAuthenticated={() => setAuthenticated(true)} />;
  }

  const navItems: { id: ScreenId; labelKey: TranslationKey }[] = [
    { id: "dashboard", labelKey: "navDashboard" },
    { id: "projects", labelKey: "navProjects" },
    { id: "conversations", labelKey: "navConversations" },
    { id: "tasks", labelKey: "navTasks" },
    { id: "agents", labelKey: "navAgents" },
    { id: "memory", labelKey: "navMemory" },
    { id: "knowledge", labelKey: "navKnowledge" },
    { id: "toolsApprovals", labelKey: "navToolsApprovals" },
    { id: "budgets", labelKey: "navBudgets" },
    { id: "soc", labelKey: "navSoc" },
    { id: "audit", labelKey: "navAudit" },
    { id: "notifications", labelKey: "navNotifications" },
    { id: "admin", labelKey: "navAdmin" },
    { id: "account", labelKey: "navAccount" },
    { id: "preferences", labelKey: "navPreferences" },
  ];

  const inActiveProject = (items: Record<string, unknown>[]) => items.filter((item) => {
    const projectId = item.project_id;
    return projectId === undefined || projectId === null || String(projectId) === activeProjectId;
  });
  const activeTasks = inActiveProject(tasks);
  const activeConversations = inActiveProject(conversations);
  const activeAgentCatalog = inActiveProject(agentCatalog);
  const activeAgentInstances = inActiveProject(agentInstances);
  const activeMemories = inActiveProject(memories);
  const activeDocuments = inActiveProject(documents);
  const activeApprovals = inActiveProject(approvals);
  const activeProjects = projects.filter((project) => String(project.status || "active") === "active");


  return (
    <div className="app-shell">
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Button variant="secondary" className="btn btn-secondary mobile-menu-btn" onClick={() => setMobileMenuOpen((v) => !v)} aria-label="Menu">
            ☰
          </Button>
          <Button variant="secondary" onClick={() => setSidebarCollapsed((v) => !v)} aria-label={t("collapseSidebar")}>
            ⇄
          </Button>
          <strong>{t("appTitle")}</strong>
          <select
            className="input"
            style={{ width: 190, maxWidth: "34vw" }}
            aria-label={t("projectSelect")}
            value={activeProjectId}
            disabled={activeProjects.length === 0}
            onChange={(event) => setActiveProjectId(event.target.value)}
          >
            {activeProjects.length === 0 && <option value="">{t("noProjects")}</option>}
            {activeProjects.map((project) => (
              <option key={String(project.id)} value={String(project.id)}>{String(project.name)}</option>
            ))}
          </select>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <Button variant="secondary" onClick={() => setLang(lang === "ar" ? "en" : "ar")}>
            {lang === "ar" ? "EN" : "عربي"}
          </Button>
          <Button variant="secondary" onClick={() => setTheme(theme === "night" ? "day" : "night")} data-testid="theme-toggle">
            {theme === "night" ? t("themeToggleToDay") : t("themeToggleToNight")}
          </Button>
          <Button variant="secondary" onClick={loadAll}>{t("refresh")}</Button>
          <Button variant="secondary" onClick={handleLogout}>{t("logout")}</Button>
        </div>
      </header>

      <div className="workspace-body">
        {mobileMenuOpen && <div className="sidebar-backdrop" onClick={() => setMobileMenuOpen(false)} aria-hidden="true" />}
        <aside className={`sidebar ${sidebarCollapsed ? "collapsed" : ""} ${mobileMenuOpen ? "" : "mobile-closed"}`} aria-label="Primary Navigation">
          {navItems.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-item ${screen === item.id ? "active" : ""}`}
              onClick={() => {
                setScreen(item.id);
                setMobileMenuOpen(false);
              }}
            >
              <span>{sidebarCollapsed ? t(item.labelKey).slice(0, 2) : t(item.labelKey)}</span>
            </button>
          ))}
        </aside>

        <main className="main-content">
          {error && <StateBanner tone="error" message={error} onRetry={loadAll} retryLabel={t("retry")} />}
          {loading && <StateBanner tone="info" message={t("loadingData")} />}

          {screen === "dashboard" && (
            <DashboardScreen projects={projects} agents={activeAgentInstances} tasks={activeTasks} approvals={activeApprovals} budget={budget} />
          )}
          {screen === "projects" && (
            <ProjectsScreen projects={projects} activeProjectId={activeProjectId} onSelectProject={setActiveProjectId} onReload={loadAll} />
          )}
          {screen === "conversations" && (
            <ConversationsScreen projectId={activeProjectId} conversations={activeConversations} onReload={loadAll} />
          )}
          {screen === "tasks" && <TasksScreen projectId={activeProjectId} tasks={activeTasks} onReload={loadAll} />}
          {screen === "agents" && <AgentsScreen catalog={activeAgentCatalog} instances={activeAgentInstances} />}
          {screen === "memory" && <MemoryScreen projectId={activeProjectId} memories={activeMemories} onReload={loadAll} />}
          {screen === "knowledge" && <KnowledgeScreen projectId={activeProjectId} documents={activeDocuments} onReload={loadAll} />}
          {screen === "toolsApprovals" && <ToolsAndApprovalsScreen tools={tools} approvals={activeApprovals} onReload={loadAll} />}
          {screen === "budgets" && <BudgetsUsageScreen budget={budget} usage={usage} onReload={loadAll} />}
          {screen === "soc" && (
            <>
              <SocSecurityScreen assets={socAssets} events={socEvents} rules={socRules} incidents={socIncidents} onReload={loadAll} />
              <AdminSecurityPanels />
            </>
          )}
          {(screen === "audit" || screen === "notifications" || screen === "admin" || screen === "account" || screen === "preferences") && (
            <AuditAndAdminScreens
              mode={screen}
              audits={audits}
              notifications={notifications}
              devices={devices}
              integrations={integrations}
              skills={skills}
              me={me}
              onReload={loadAll}
            />
          )}
        </main>
      </div>
    </div>
  );
}

function FreezeNotice() {
  const { lang } = useI18n();
  const [frozen, setFrozen] = useState(false);
  useEffect(() => {
    let alive = true;
    const base = (import.meta.env.VITE_API_URL || "/api/v1").replace(/\/+$/, "");
    fetch(`${base}/public/status`)
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => {
        if (alive && j && j.data && j.data.frozen === true) setFrozen(true);
      })
      .catch(() => undefined);
    return () => {
      alive = false;
    };
  }, []);
  if (!frozen) return null;
  return (
    <div
      role="status"
      dir={lang === "ar" ? "rtl" : "ltr"}
      lang={lang}
      data-testid="freeze-notice"
      style={{
        position: "relative",
        zIndex: 30,
        padding: "12px 16px",
        textAlign: "center",
        fontWeight: 600,
        background: "var(--banner-bg)",
        color: "var(--banner-text)",
        borderBottom: "1px solid var(--banner-border)",
      }}
    >
      {lang === "ar"
        ? "المنصة مغلقة مؤقتاً لأعمال التطوير والتحسين، وستعود قريباً بإذن الله. شكراً لصبركم."
        : "The platform is temporarily closed for development and improvements. It will be back soon. Thank you for your patience."}
    </div>
  );
}

export default function App() {
  return (
    <I18nProvider>
      <FreezeNotice />
      <DashboardApp />
    </I18nProvider>
  );
}
