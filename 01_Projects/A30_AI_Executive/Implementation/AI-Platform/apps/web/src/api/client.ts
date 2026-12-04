import { ERROR_COPY_BY_CODE, errorCopyFor } from "./errorCopy";
import { notifySessionExpired } from "./sessionExpiry";
import { reportApiFailure } from "../errorReporting";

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
const HAS_ARABIC = /[\u0600-\u06FF]/;
const NETWORK_MESSAGE = { ar: "تعذّر الاتصال بالخادم. تأكد من الإنترنت وأعد المحاولة.", en: "Unable to reach the server. Check your connection and retry." };

function currentLang(): "ar" | "en" {
  try {
    return window.localStorage.getItem("ai_pref_lang") === "en" ? "en" : "ar";
  } catch {
    return "ar";
  }
}

/** Error thrown when fetch itself fails (offline, DNS, CORS, aborted). */
function networkError(): ApiClientError {
  return new ApiClientError("NETWORK_ERROR", NETWORK_MESSAGE[currentLang()], 0);
}

/**
 * Turn any thrown value into text that is safe to show: API errors keep their
 * localized message, everything else (TypeError, DOMException, JSON parse
 * errors) becomes a generic localized message instead of raw English.
 */
export function friendlyError(err: unknown): string {
  const lang = currentLang();
  if (err instanceof ApiClientError) return err.message;
  const name = (err as { name?: string } | null)?.name;
  if (name === "NotAllowedError" || name === "SecurityError") {
    return lang === "ar" ? "ما في صلاحية للميكروفون. فعّلها من إعدادات المتصفح وجرّب مرة تانية." : "Microphone permission was denied. Allow it in browser settings and try again.";
  }
  if (name === "NotFoundError") {
    return lang === "ar" ? "ما لقيت ميكروفون على هالجهاز." : "No microphone was found on this device.";
  }
  if (err instanceof TypeError) return NETWORK_MESSAGE[lang];
  return lang === "ar" ? "صار خطأ غير متوقع، أعد المحاولة." : "An unexpected error occurred, please retry.";
}

export function localizeApiMessage(code: string, msg: string, status = 0): string {
  const lang = currentLang();
  if (lang === "en") {
    // Known server messages are safe to show as-is; everything else maps by
    // code or status. Unknown English server text is never shown.
    if (Object.prototype.hasOwnProperty.call(AR_MESSAGES, msg) && msg !== "Request failed") return msg;
    return errorCopyFor(code, status, "en");
  }
  // Known message, then code/status table. An Arabic message from the server
  // is kept only when the code is not in the table.
  if (AR_MESSAGES[msg] && msg !== "Request failed") return AR_MESSAGES[msg];
  if (ERROR_COPY_BY_CODE[code]) return ERROR_COPY_BY_CODE[code].ar;
  if (HAS_ARABIC.test(msg)) return msg;
  return errorCopyFor(code, status, "ar");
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

export function getCookie(name: string): string {
  const match = document.cookie.match(new RegExp(`(^| )${name}=([^;]+)`));
  return match ? decodeURIComponent(match[2]) : "";
}

// W12: session hint for boot gating. The API mirrors every ai_access_token
// set/clear onto this JS-readable cookie (apps/api/app/session_hint_mw.py), so
// a browser that never logged in sends zero authenticated boot requests
// instead of three that all 401. The hint is a UX optimization, never a
// security boundary: the server stays authoritative, and a stale hint costs
// one 401 cycle that clears it. Stored Bearer tokens also count, because the
// localStorage fallback path can hold a session without any cookies.
const SESSION_HINT_COOKIE = "a30_session_hint";

export function hasSessionHint(): boolean {
  try {
    if (getCookie(SESSION_HINT_COOKIE)) return true;
    return Boolean(getStoredAccessToken() || getStoredRefreshToken());
  } catch {
    return false;
  }
}

export function clearSessionHint(): void {
  try {
    document.cookie = `${SESSION_HINT_COOKIE}=; Max-Age=0; Path=/`;
  } catch {
    // Ignore: nothing readable to clear.
  }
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

async function safeFetch(input: string, init: RequestInit): Promise<Response> {
  const method = String(init.method || "GET").toUpperCase();
  // Reads are idempotent: one quiet retry absorbs a dropped connection or a free-tier
  // cold start without surfacing a "can't reach the server" error. Writes never retry.
  const attempts = method === "GET" || method === "HEAD" ? 2 : 1;
  for (let attempt = 1; ; attempt += 1) {
    try {
      return await fetch(input, init);
    } catch (err) {
      if ((err as { name?: string } | null)?.name === "AbortError") throw err;
      if (attempt >= attempts) {
        reportApiFailure(method, input, 0, "NETWORK_ERROR");
        throw networkError();
      }
      await new Promise((resolve) => setTimeout(resolve, 700));
    }
  }
}

// B033: GET /me is asked for three times in one boot (session check, loadAll, a subscriber panel
// summary). Keep the last good answer for 30 s. Any write clears it, so a profile or security change
// is never hidden; errors are never cached.
export const ME_CACHE_TTL_MS = 30_000;
let meCache: { at: number; value: unknown } | null = null;

export function clearMeCache(): void {
  meCache = null;
}

export function primeMeCache(value: unknown, now = Date.now()): void {
  meCache = { at: now, value };
}

export async function apiFetchMe<T>(opts: { force?: boolean; now?: number } = {}): Promise<T> {
  const now = opts.now ?? Date.now();
  if (!opts.force && meCache && now - meCache.at < ME_CACHE_TTL_MS) return meCache.value as T;
  const value = await apiFetch<T>("/me");
  primeMeCache(value, opts.now ?? Date.now());
  return value;
}

export async function apiFetch<T>(path: string, init?: RequestInit, allowRetry = true): Promise<T> {
  const method = (init?.method || "GET").toUpperCase();
  const isMutating = !["GET", "HEAD", "OPTIONS"].includes(method);
  if (isMutating) meCache = null;
  const csrf = isMutating ? getCookie("ai_csrf_token") : "";
  const accessToken = getStoredAccessToken();

  const res = await safeFetch(`${API_BASE}${path}`, {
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
  if (res.status === 401 && !path.startsWith("/auth/")) notifySessionExpired();

  type Payload = { data?: T; error?: { code?: string; message?: string }; message?: string };
  let payload = null as Payload | null;
  try {
    payload = (await res.json()) as Payload;
  } catch {
    // Non-JSON body (a proxy 502 page while the free-tier API wakes up).
    if (res.ok) throw new ApiClientError("INTERNAL_ERROR", localizeApiMessage("INTERNAL_ERROR", "Request failed", 500), 500);
  }

  if (!res.ok) {
    const code = payload?.error?.code || "INTERNAL_ERROR";
    const msg = payload?.error?.message || payload?.message || "Request failed";
    reportApiFailure(method, path, res.status, code);
    throw new ApiClientError(code, localizeApiMessage(code, msg, res.status), res.status);
  }
  if (!payload) throw new ApiClientError("INTERNAL_ERROR", localizeApiMessage("INTERNAL_ERROR", "Request failed", 500), 500);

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

  const res = await safeFetch(`${API_BASE}${path}`, {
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
  if (res.status === 401 && !path.startsWith("/auth/")) notifySessionExpired();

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
    reportApiFailure(method, path, res.status, code);
    throw new ApiClientError(code, localizeApiMessage(code, msg, res.status), res.status);
  }

  return res.blob();
}

/**
 * Idempotency key that also works on older Android WebViews, where
 * crypto.randomUUID (Chrome 92+) is missing and calling it threw a TypeError
 * that surfaced as "Unable to reach the server".
 */
export function newIdempotencyKey(): string {
  const g = globalThis as { crypto?: Crypto };
  if (g.crypto && typeof g.crypto.randomUUID === "function") return g.crypto.randomUUID();
  const bytes = new Uint8Array(16);
  if (g.crypto && typeof g.crypto.getRandomValues === "function") g.crypto.getRandomValues(bytes);
  else for (let i = 0; i < 16; i++) bytes[i] = Math.floor(Math.random() * 256);
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const h = Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}
