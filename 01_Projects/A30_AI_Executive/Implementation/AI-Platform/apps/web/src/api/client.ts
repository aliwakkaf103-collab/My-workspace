const API_BASE = (import.meta.env.VITE_API_URL || "/api/v1").replace(/\/+$/, "");

export class ApiClientError extends Error {
  readonly code: string;
  readonly status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.code = code;
    this.status = status;
  }
}

export interface ApiList<T = Record<string, unknown>> {
  items: T[];
  next_cursor?: string | null;
}

function getCookie(name: string): string {
  const match = document.cookie.match(new RegExp(`(^| )${name}=([^;]+)`));
  return match ? decodeURIComponent(match[2]) : "";
}

function getPostHogHeaders(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const distinctId = window.posthog?.get_distinct_id?.();
  const sessionId = window.posthog?.get_session_id?.();
  return {
    ...(typeof distinctId === "string" && distinctId ? { "X-POSTHOG-DISTINCT-ID": distinctId } : {}),
    ...(typeof sessionId === "string" && sessionId ? { "X-POSTHOG-SESSION-ID": sessionId } : {}),
  };
}

let refreshInFlight: Promise<boolean> | null = null;

async function tryRefreshSession(): Promise<boolean> {
  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      try {
        const csrf = getCookie("ai_csrf_token");
        const res = await fetch(`${API_BASE}/auth/refresh`, {
          method: "POST",
          credentials: "include",
          headers: {
            "Content-Type": "application/json",
            ...(csrf ? { "X-CSRF-Token": csrf } : {}),
            ...getPostHogHeaders(),
          },
        });
        return res.ok;
      } catch {
        return false;
      } finally {
        refreshInFlight = null;
      }
    })();
  }
  return refreshInFlight;
}

export async function apiFetch<T>(path: string, init?: RequestInit, allowRetry = true): Promise<T> {
  const method = (init?.method || "GET").toUpperCase();
  const isMutating = !["GET", "HEAD", "OPTIONS"].includes(method);
  const csrf = isMutating ? getCookie("ai_csrf_token") : "";

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      ...getPostHogHeaders(),
      ...(init?.headers || {}),
    },
  });

  if (res.status === 401 && allowRetry && !path.startsWith("/auth/")) {
    const refreshed = await tryRefreshSession();
    if (refreshed) {
      return apiFetch<T>(path, init, false);
    }
  }

  const payload = (await res.json()) as {
    data?: T;
    error?: { code?: string; message?: string };
    message?: string;
  };

  if (!res.ok) {
    const code = payload?.error?.code || "INTERNAL_ERROR";
    const msg = payload?.error?.message || payload?.message || "Request failed";
    throw new ApiClientError(code, msg, res.status);
  }

  return (payload.data !== undefined ? payload.data : (payload as unknown as T));
}
