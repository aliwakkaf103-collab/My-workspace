import React, { useCallback, useEffect, useRef, useState } from "react";
import { apiFetch, ApiList, clearAuthTokens, friendlyError } from "./api/client";
import { StateBanner, Button } from "./components/ui";
import { ChunkBoundary } from "./components/lazy";
import { BottomTabBar, PageHeader, ScreenId, SidebarNav, Topbar } from "./components/chrome";
import { I18nProvider, useI18n } from "./i18n/I18nContext";
import { AuthScreen } from "./screens/AuthScreen";
import { ConversationsScreen } from "./screens/ConversationsScreen";
import { AgentsScreen, DashboardScreen, ProjectsScreen, TasksScreen } from "./screens/CoreScreens";
import {
  AuditAndAdminScreens,
  BudgetsUsageScreen,
  KnowledgeScreen,
  MemoryScreen,
  ToolsAndApprovalsScreen,
} from "./screens/KnowledgeAndGovernanceScreens";

import { PwaInstallPrompt } from "./pwa/InstallPrompt";
import { TranslationKey } from "./i18n/translations";
import { qaItems, qaMode } from "./qaPreview";
import { captureEvent, identifyUser, resetAnalytics } from "./analytics";

// Rarely opened screens load on demand to keep the first bundle small.
const SubscriberPanels = React.lazy(() => import("./subscriber").then((m) => ({ default: m.SubscriberPanels })));
const SocSecurityScreen = React.lazy(() => import("./screens/SocSecurityScreen").then((m) => ({ default: m.SocSecurityScreen })));
const AdminSecurityPanels = React.lazy(() => import("./admin/security").then((m) => ({ default: m.AdminSecurityPanels })));

const SCREEN_TITLE_KEY: Record<ScreenId, TranslationKey> = {
  dashboard: "navDashboard",
  mySpace: "navMySpace",
  projects: "navProjects",
  conversations: "navConversations",
  history: "navChatHistory",
  tasks: "navTasks",
  agents: "navAgents",
  memory: "navMemory",
  knowledge: "navKnowledge",
  toolsApprovals: "navToolsApprovals",
  budgets: "navBudgets",
  soc: "navSoc",
  audit: "navAudit",
  notifications: "navNotifications",
  admin: "navAdmin",
  account: "navAccount",
  preferences: "navPreferences",
};

function screenTitleKeyFor(id: ScreenId): TranslationKey {
  return SCREEN_TITLE_KEY[id];
}

function DashboardApp() {
  const { t, lang } = useI18n();
  const [authenticated, setAuthenticated] = useState(false);
  const [checkingSession, setCheckingSession] = useState(true);
  const [screen, setScreen] = useState<ScreenId>("conversations") // fresh launch = a new empty chat (the home face);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [chatResetKey, setChatResetKey] = useState(0);
  const [openRequest, setOpenRequest] = useState<{ id: string; key: number } | null>(null);
  const [lastChatId, setLastChatId] = useState<string>(""); // conversation last open ("" = a fresh draft)
  const [convView, setConvView] = useState<"chat" | "list">("chat");
  const [lastLoadedAt, setLastLoadedAt] = useState<Date | null>(null);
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

  // A background refresh (after a send, rename, mark-read, reconnect) that fails must not
  // paint the red banner over data that is already on screen. Only the first load and the
  // user's own Retry press surface the error.
  const loadedOnceRef = useRef(false);
  const manualReloadRef = useRef(false);
  const loadAll = useCallback(async () => {
    setLoading(true);
    const manual = manualReloadRef.current;
    manualReloadRef.current = false;
    if (!loadedOnceRef.current || manual) setError(null);
    try {
      const [meRes, p, c, tk, cat, inst, mem, doc, tl, ap, bdg, usg, au, ntf, dev, intg, sk, sAs, sEv, sRu, sIn] = await Promise.all([
        apiFetch<Record<string, unknown>>("/me"),
        apiFetch<ApiList>("/projects"),
        apiFetch<ApiList>("/conversations?limit=100"),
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
      setTasks(qaItems("tasks", tk.items));
      setAgentCatalog(cat.items);
      setAgentInstances(inst.items);
      setMemories(qaItems("memories", mem.items));
      setDocuments(doc.items);
      setTools(tl.items);
      setApprovals(qaItems("approvals", ap.items));
      setBudget(bdg);
      setUsage(qaItems("usage", usg.items));
      setAudits(qaItems("audits", au.items));
      setNotifications(qaItems("notifications", ntf.items));
      setDevices(qaItems("devices", dev.items));
      setIntegrations(intg.items);
      setSkills(qaItems("skills", sk.items));
      setSocAssets(sAs.items);
      setSocEvents(sEv.items);
      setSocRules(sRu.items);
      setSocIncidents(sIn.items);
      setLastLoadedAt(new Date());
      loadedOnceRef.current = true;
      setError(null);
    } catch (err) {
      if (!loadedOnceRef.current || manual) setError(friendlyError(err));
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

  useEffect(() => {
    if (!drawerOpen) return undefined;
    const root = document.documentElement;
    const prev = root.style.overflow;
    root.style.overflow = "hidden";
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setDrawerOpen(false);
    };
    const onResize = () => {
      if (window.innerWidth > 768) setDrawerOpen(false);
    };
    document.addEventListener("keydown", onKey);
    window.addEventListener("resize", onResize);
    return () => {
      root.style.overflow = prev;
      document.removeEventListener("keydown", onKey);
      window.removeEventListener("resize", onResize);
    };
  }, [drawerOpen]);

  // Tab/PWA title follows the screen, so history and the app switcher say where you are.
  useEffect(() => {
    if (!authenticated) {
      document.title = `A30 — ${t("appShortTitle")}`;
      return;
    }
    document.title = `${t(screenTitleKeyFor(screen))} · A30`;
  }, [authenticated, screen, t]);

  // Connectivity: show a banner while offline, and refresh data when it returns.
  const [online, setOnline] = useState(typeof navigator === "undefined" ? true : navigator.onLine);
  useEffect(() => {
    const up = () => {
      setOnline(true);
      if (authenticated) void loadAll();
    };
    const down = () => setOnline(false);
    window.addEventListener("online", up);
    window.addEventListener("offline", down);
    return () => {
      window.removeEventListener("online", up);
      window.removeEventListener("offline", down);
    };
  }, [authenticated, loadAll]);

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


  const meUser = (me?.user as Record<string, unknown> | undefined) || {};
  const displayName = String(meUser.display_name || meUser.email || "");
  const email = String(meUser.email || "");
  const unreadCount = notifications.filter((n) => !n.read_at).length;
  const activeProject = activeProjects.find((project) => String(project.id) === activeProjectId);

  const selectScreen = (id: ScreenId) => {
    // The conversations tab RESUMES the chat the user was last in. A fresh chat only comes from a fresh
    // launch (initial state) or the explicit new-chat action (startNewChat).
    if (id === "conversations") {
      if (!(screen === "conversations" && convView === "chat")) {
        setOpenRequest((prev) => (lastChatId ? { id: lastChatId, key: (prev?.key ?? 0) + 1 } : null));
      }
    } else {
      setOpenRequest(null); // a stale "open this conversation" request must not hijack a later visit
    }
    setScreen(id);
    setDrawerOpen(false);
  };

  // Explicit new-chat action (header +, list +, sidebar): the only way to a fresh chat after launch.
  const startNewChat = () => {
    setChatResetKey((k) => k + 1);
    setOpenRequest(null);
    setLastChatId("");
    setScreen("conversations");
    setDrawerOpen(false);
  };

  // Choosing a specific conversation (sidebar recent list) opens THAT conversation, never a fresh chat.
  const openChat = (id: string) => {
    setOpenRequest((prev) => ({ id, key: (prev?.key ?? 0) + 1 }));
    setScreen("conversations");
    setDrawerOpen(false);
  };
  const recentChats = activeConversations
    .filter((c) => String(c.last_message || "").length > 0)
    .slice(0, 6)
    .map((c) => ({ id: String(c.id), title: String(c.title || "").trim() || t("newChat") }));

  const hour = new Date().getHours();
  const greetingKey = hour >= 5 && hour < 12 ? "greetingMorning" : hour >= 12 && hour < 18 ? "greetingAfternoon" : "greetingEvening"; // 00:00-04:59 counts as evening/night
  const firstName = displayName.trim().split(/\s+/)[0] || "";
  const pad = (n: number) => String(n).padStart(2, "0");
  const lastUpdatedText = lastLoadedAt ? `${t("lastUpdated")} ${pad(lastLoadedAt.getHours())}:${pad(lastLoadedAt.getMinutes())}` : "";
  const dashboardSubtitle = [activeProject ? String(activeProject.name) : "", lastUpdatedText].filter(Boolean).join(" · ");
  const screenTitleKey = SCREEN_TITLE_KEY;

  const immersive = screen === "conversations" && convView === "chat";

  return (
    <div className={`app-shell${immersive ? " chat-immersive" : ""}`}>
      <a
        className="skip-link"
        href="#main-content"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("main-content")?.focus();
        }}
      >
        {t("skipToContent")}
      </a>
      <Topbar
        projects={activeProjects}
        activeProjectId={activeProjectId}
        onSelectProject={setActiveProjectId}
        unreadCount={unreadCount}
        onBell={() => selectScreen("notifications")}
        onRefresh={loadAll}
        onOpenDrawer={() => setDrawerOpen(true)}
        displayName={displayName}
        email={email}
        onAccount={() => selectScreen("account")}
        onLogout={handleLogout}
      />

      <div className="workspace-body">
        <SidebarNav screen={screen} onSelect={selectScreen} open={drawerOpen} onClose={() => setDrawerOpen(false)} recentChats={recentChats} onOpenChat={openChat} onNewChat={startNewChat} />

        <main className="main-content" id="main-content" tabIndex={-1}>
          {!online && <StateBanner tone="error" message={t("offlineBanner")} />}
          {qaMode() && <StateBanner tone="info" message={`QA preview (?qa=${qaMode()}): local to this tab, not real data. Remove ?qa= and reload to exit.`} />}
          {error && <StateBanner tone="error" message={error} onRetry={() => { manualReloadRef.current = true; void loadAll(); }} retryLabel={t("retry")} />}
          {loading && <StateBanner tone="info" message={t("loadingData")} />}

          <PageHeader
            title={screen === "dashboard" ? `${t(greetingKey)}${firstName ? (lang === "ar" ? "، " : ", ") + firstName : ""}` : t(screenTitleKey[screen])}
            subtitle={screen === "dashboard" ? dashboardSubtitle : undefined}
            extraActions={screen === "dashboard" ? <Button onClick={() => setScreen("tasks")}>+ {t("newTask")}</Button> : undefined}
          />
          {screen === "dashboard" && (
            <DashboardScreen
              projects={projects}
              agents={activeAgentInstances}
              tasks={activeTasks}
              approvals={activeApprovals}
              budget={budget}
              audits={audits}
              onReload={loadAll}
              onGoToApprovals={() => setScreen("toolsApprovals")}
            />
          )}
          {screen === "projects" && (
            <ProjectsScreen projects={projects} activeProjectId={activeProjectId} onSelectProject={setActiveProjectId} onReload={loadAll} />
          )}
          {(screen === "conversations" || screen === "history") && (
            <ConversationsScreen
              projectId={activeProjectId}
              conversations={activeConversations}
              onReload={loadAll}
              startView={screen === "history" ? "list" : "chat"}
              resetKey={chatResetKey}
              onViewChange={setConvView}
              openRequest={openRequest}
              onActiveChat={setLastChatId}
              onNewChatRequest={startNewChat}
            />
          )}
          {screen === "mySpace" && (
            <ChunkBoundary message={t("chunkLoadFailed")} retryLabel={t("retry")}>
              <React.Suspense fallback={<StateBanner tone="info" message={t("loadingData")} />}>
                <SubscriberPanels />
              </React.Suspense>
            </ChunkBoundary>
          )}
          {screen === "tasks" && <TasksScreen projectId={activeProjectId} tasks={activeTasks} onReload={loadAll} />}
          {screen === "agents" && <AgentsScreen catalog={activeAgentCatalog} instances={activeAgentInstances} />}
          {screen === "memory" && <MemoryScreen projectId={activeProjectId} memories={activeMemories} onReload={loadAll} />}
          {screen === "knowledge" && <KnowledgeScreen projectId={activeProjectId} documents={activeDocuments} onReload={loadAll} />}
          {screen === "toolsApprovals" && <ToolsAndApprovalsScreen tools={tools} approvals={activeApprovals} onReload={loadAll} />}
          {screen === "budgets" && <BudgetsUsageScreen budget={budget} usage={usage} onReload={loadAll} />}
          {screen === "soc" && (
            <ChunkBoundary message={t("chunkLoadFailed")} retryLabel={t("retry")}>
              <React.Suspense fallback={<StateBanner tone="info" message={t("loadingData")} />}>
                <SocSecurityScreen assets={socAssets} events={socEvents} rules={socRules} incidents={socIncidents} onReload={loadAll} />
                <AdminSecurityPanels />
              </React.Suspense>
            </ChunkBoundary>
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
      <BottomTabBar screen={screen} onSelect={selectScreen} onOpenDrawer={() => setDrawerOpen(true)} />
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
      <PwaInstallPrompt />
    </I18nProvider>
  );
}
