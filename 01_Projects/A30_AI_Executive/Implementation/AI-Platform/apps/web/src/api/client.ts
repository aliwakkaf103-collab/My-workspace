const API_BASE = (import.meta.env.VITE_API_URL || "/api/v1").replace(/\/+$/, "");

// Bearer-token session fallback. The API sets HttpOnly cookies at login, but
// the command center is served from a different site than the API
// (*.onrender.com subdomains are separate sites), so browsers that block
// third-party cookies never send them and every request fails with
// "Missing authentication token". The login and refresh responses also
// return the tokens in the JSON body, so we keep a copy in localStorage and
// send Authorization: Bearer alongside the cookies. When cookies work, the
// server accepts either; Bearer simply makes auth independent of cookie
// policy. Trade-off: tokens in localStorage are readable by any script
// running on this origin, unlike HttpOnly cookies.
const TOKEN_STORAGE_KEYS = {
  access: "a30_access_token",
  refresh: "a30_refresh_token",
  csrf: "a30_csrf_token",
} as const;

export interface AuthTokenSet {
  access_token?: string;
  refresh_token?: string;
  csrf_token?: string;
}

export function storeAuthTokens(tokens: AuthTokenSet): void {
  try {
    if (tokens.access_token) localStorage.setItem(TOKEN_STORAGE_KEYS.access, tokens.access_token);
    if (tokens.refresh_token) localStorage.setItem(TOKEN_STORAGE_KEYS.refresh, tokens.refresh_token);
    if (tokens.csrf_token) localStorage.setItem(TOKEN_STORAGE_KEYS.csrf, tokens.csrf_token);
  } catch {
    // Storage unavailable (private mode quota, disabled storage); cookies may still carry the session.
  }
}

export function clearAuthTokens(): void {
  try {
    localStorage.removeItem(TOKEN_STORAGE_KEYS.access);
    localStorage.removeItem(TOKEN_STORAGE_KEYS.refresh);
    localStorage.removeItem(TOKEN_STORAGE_KEYS.csrf);
  } catch {
    // Ignore: nothing readable to clear.
  }
}

function getStoredAccessToken(): string {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEYS.access) || "";
  } catch {
    return "";
  }
}

function getStoredRefreshToken(): string {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEYS.refresh) || "";
  } catch {
    return "";
  }
}

const AR_MESSAGES: Record<string, string> = {
  "Invalid credentials": "البريد الإلكتروني أو كلمة المرور غير صحيحة.",
  "Invalid or expired code": "الرمز غير صحيح أو منتهي الصلاحية.",
  "Email is already registered": "هذا البريد الإلكتروني مسجّل مسبقاً.",
  "Tenant slug is already taken": "معرّف المساحة مستخدم مسبقاً، جرّب معرّفاً آخر.",
  "Missing authentication token": "انتهت الجلسة، سجّل الدخول من جديد.",
  "Session has been revoked": "انتهت الجلسة، سجّل الدخول من جديد.",
  "Refresh token expired": "انتهت الجلسة، سجّل الدخول من جديد.",
  "Invalid or expired token": "انتهت الجلسة، سجّل الدخول من جديد.",
  "Access is temporarily restricted": "الوصول مقيّد مؤقتاً.",
  "Registration is temporarily closed": "التسجيل مغلق مؤقتاً.",
  "Missing or invalid CSRF token": "تعذّر التحقق من الطلب، حدّث الصفحة وأعد المحاولة.",
  "Gmail is not connected - complete the Google consent flow first": "Gmail غير مربوط بعد، أكمل الربط عبر Google أولاً.",
  "Request failed": "فشل الطلب، أعد المحاولة.",
};
const AR_BY_CODE: Record<string, string> = {
  UNAUTHENTICATED: "انتهت الجلسة أو بيانات الدخول غير صحيحة.",
  RATE_LIMITED: "محاولات كثيرة، انتظر قليلاً ثم أعد المحاولة.",
  INTERNAL_ERROR: "حدث خطأ في الخادم، أعد المحاولة بعد قليل.",
  NOT_FOUND: "العنصر المطلوب غير موجود.",
  POLICY_DENIED: "هذا الإجراء غير مسموح لحسابك.",
  UPSTREAM_ERROR: "تعذّر الاتصال بخدمة خارجية، أعد المحاولة.",
};

function localizeApiMessage(code: string, msg: string): string {
  let lang = "ar";
  try {
    lang = window.localStorage.getItem("ai_pref_lang") === "en" ? "en" : "ar";
  } catch {
    /* default ar */
  }
  if (lang === "en") return msg;
  return AR_MESSAGES[msg] || AR_BY_CODE[code] || msg;
}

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
        const storedRefresh = getStoredRefreshToken();
        const res = await fetch(`${API_BASE}/auth/refresh`, {
          method: "POST",
          credentials: "include",
          headers: {
            "Content-Type": "application/json",
            ...(csrf ? { "X-CSRF-Token": csrf } : {}),
            ...getPostHogHeaders(),
          },
          // Cookie-auth refresh needs no body; the stored-token path sends it explicitly.
          ...(storedRefresh ? { body: JSON.stringify({ refresh_token: storedRefresh }) } : {}),
        });
        if (!res.ok) return false;
        try {
          const payload = (await res.json()) as { data?: AuthTokenSet };
          if (payload?.data) storeAuthTokens(payload.data);
        } catch {
          // Cookie-only refresh succeeded without a parsable body; nothing to store.
        }
        return true;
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
  const accessToken = getStoredAccessToken();

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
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
    throw new ApiClientError(code, localizeApiMessage(code, msg), res.status);
  }

  return (payload.data !== undefined ? payload.data : (payload as unknown as T));
}

/**
 * Binary variant of apiFetch for endpoints that return raw bytes (e.g.
 * /chat/tts audio/wav). Same auth headers, CSRF and 401-refresh behavior;
 * error bodies are JSON, success bodies come back as a Blob.
 */
export async function apiFetchBlob(path: string, init?: RequestInit, allowRetry = true): Promise<Blob> {
  const method = (init?.method || "GET").toUpperCase();
  const isMutating = !["GET", "HEAD", "OPTIONS"].includes(method);
  const csrf = isMutating ? getCookie("ai_csrf_token") : "";
  const accessToken = getStoredAccessToken();

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
      ...getPostHogHeaders(),
      ...(init?.headers || {}),
    },
  });

  if (res.status === 401 && allowRetry && !path.startsWith("/auth/")) {
    const refreshed = await tryRefreshSession();
    if (refreshed) {
      return apiFetchBlob(path, init, false);
    }
  }

  if (!res.ok) {
    let code = "INTERNAL_ERROR";
    let msg = "Request failed";
    try {
      const payload = (await res.json()) as { error?: { code?: string; message?: string }; message?: string };
      code = payload?.error?.code || code;
      msg = payload?.error?.message || payload?.message || msg;
    } catch {
      // Non-JSON error body; keep defaults.
    }
    throw new ApiClientError(code, localizeApiMessage(code, msg), res.status);
  }

  return res.blob();
}
