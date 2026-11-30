export interface PostHogClient {
  identify: (distinctId: string) => void;
  reset: () => void;
  capture: (event: string, properties?: Record<string, unknown>) => void;
  init: (projectToken: string, options: Record<string, unknown>) => void;
  __loaded?: boolean;
}

declare global {
  interface Window {
    posthog?: PostHogClient;
  }
}

interface AnalyticsConfig {
  enabled?: boolean;
  projectToken?: string;
  project_token?: string;
  host?: string;
}

async function fetchConfig(path: string): Promise<AnalyticsConfig | null> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 1800);
  try {
    const response = await fetch(path, { cache: "no-store", signal: controller.signal });
    if (!response.ok) return null;
    const payload = await response.json() as { data?: AnalyticsConfig } & AnalyticsConfig;
    return payload.data || payload;
  } catch {
    return null;
  } finally {
    window.clearTimeout(timeout);
  }
}

function installPostHog(projectToken: string, host: string): void {
  const globalWindow = window as Window & { posthog?: any };
  if (globalWindow.posthog?.__loaded) return;

  !function (t: Document, e: any) {
    var o: string[], n: number, p: HTMLScriptElement | null, r: Element | null;
    e.__SV || (globalWindow.posthog && globalWindow.posthog.__loaded) || (
      globalWindow.posthog = e,
      e._i = [],
      e.init = function (i: string, s: Record<string, unknown>, a?: string) {
        function g(target: any, name: string) {
          const parts = name.split(".");
          if (parts.length === 2) {
            target = target[parts[0]];
            name = parts[1];
          }
          target[name] = function (...args: unknown[]) {
            target.push([name, ...args]);
          };
        }
        if (!p) {
          p = t.createElement("script");
          p.type = "text/javascript";
          p.crossOrigin = "anonymous";
          p.async = true;
          p.src = String(s.api_host).replace(".i.posthog.com", "-assets.i.posthog.com") + "/static/array.js";
          p.onerror = function () { p = null; };
          r = t.getElementsByTagName("script")[0];
          r?.parentNode?.insertBefore(p, r);
        }
        let u: any = e;
        if (a !== undefined) u = e[a] = [];
        else a = "posthog";
        u.people = u.people || [];
        Object.defineProperty(u, "toString", {
          configurable: true, enumerable: true, writable: true,
          value: function (stub?: boolean) { return "posthog" + (a !== "posthog" ? "." + a : "") + (stub ? " (stub)" : ""); },
        });
        Object.defineProperty(u.people, "toString", {
          configurable: true, enumerable: true, writable: true,
          value: function () { return u.toString(1) + ".people (stub)"; },
        });
        o = "init capture register register_once register_for_session unregister unregister_for_session getFeatureFlag getFeatureFlagResult isFeatureEnabled reloadFeatureFlags updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures on onFeatureFlags onSessionId getSurveys getActiveMatchingSurveys renderSurvey canRenderSurvey getNextSurveyStep identify setPersonProperties group resetGroups setPersonPropertiesForFlags resetPersonPropertiesForFlags setGroupPropertiesForFlags reset get_distinct_id getGroups get_session_id get_session_replay_url alias set_config startSessionRecording stopSessionRecording sessionRecordingStarted captureException loadToolbar get_property getSessionProperty createPersonProfile opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing clear_opt_in_out_capturing debug".split(" ");
        for (n = 0; n < o.length; n++) g(u, o[n]);
        e._i.push([i, s, a]);
      },
      e.__SV = 1
    );
  }(document, globalWindow.posthog || []);

  globalWindow.posthog?.init(projectToken, { api_host: host, defaults: "2026-08-30" });
}

export async function initializePostHog(): Promise<void> {
  let projectToken = import.meta.env.VITE_POSTHOG_PROJECT_TOKEN?.trim() || "";
  let host = import.meta.env.VITE_POSTHOG_HOST?.trim() || "https://us.i.posthog.com";

  if (!projectToken) {
    const pagesConfig = await fetchConfig("/analytics-config");
    if (pagesConfig?.enabled && (pagesConfig.projectToken || pagesConfig.project_token)) {
      projectToken = (pagesConfig.projectToken || pagesConfig.project_token || "").trim();
      host = pagesConfig.host?.trim() || host;
    }
  }

  if (!projectToken) {
    const apiBase = (import.meta.env.VITE_API_URL || "/api/v1").replace(/\/+$/, "");
    const apiConfig = await fetchConfig(`${apiBase}/analytics/config`);
    if (apiConfig?.enabled && (apiConfig.projectToken || apiConfig.project_token)) {
      projectToken = (apiConfig.projectToken || apiConfig.project_token || "").trim();
      host = apiConfig.host?.trim() || host;
    }
  }

  if (!projectToken) {
    if (import.meta.env.DEV) console.warn("PostHog is not configured; analytics events will not be sent.");
    return;
  }

  installPostHog(projectToken, host);
}

export function identifyUser(distinctId: string): void {
  if (distinctId) window.posthog?.identify(distinctId);
}

export function resetAnalytics(): void {
  window.posthog?.reset();
}

export function captureEvent(event: string, properties: Record<string, unknown> = {}): void {
  window.posthog?.capture(event, properties);
}
