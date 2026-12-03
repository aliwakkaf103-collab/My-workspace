// Composer drafts live in localStorage, which is shared by everyone who uses
// this browser. Every key is scoped to the signed-in user id so another
// account on the same browser never sees (or inherits) someone else's draft.
// With no known user, nothing is read or written. Logout purges all drafts.
const PREFIX = "a30_conv_draft_";
const SCOPED = `${PREFIX}u_`;
let scope = "";

export function setDraftScope(userId: string) {
  scope = String(userId || "").replace(/[^A-Za-z0-9-]/g, "");
}

function key(id: string | null | undefined): string {
  return scope ? `${SCOPED}${scope}_${id || "new"}` : "";
}

export function readDraft(id: string | null | undefined): string {
  const k = key(id);
  if (!k) return "";
  try { return localStorage.getItem(k) || ""; } catch { return ""; }
}

export function writeDraft(id: string | null | undefined, text: string) {
  const k = key(id);
  if (!k) return;
  try {
    if (text.trim()) localStorage.setItem(k, text);
    else localStorage.removeItem(k);
  } catch { /* storage unavailable: drafts simply don't persist */ }
}

export function removeDraft(id: string | null | undefined) {
  const k = key(id);
  if (!k) return;
  try { localStorage.removeItem(k); } catch { /* storage unavailable */ }
}

// Remove drafts. keepScoped=true drops only the old unscoped keys (startup);
// otherwise every draft key goes (logout).
export function purgeDrafts(keepScoped = false) {
  try {
    const names: string[] = [];
    for (let i = 0; i < localStorage.length; i++) {
      const n = localStorage.key(i);
      if (n && n.startsWith(PREFIX) && !(keepScoped && n.startsWith(SCOPED))) names.push(n);
    }
    names.forEach((n) => localStorage.removeItem(n));
  } catch { /* storage unavailable */ }
}

// W22: the composer text is written to storage while typing (debounced), not only on
// conversation switch, so a reload, a closed tab or a killed mobile PWA keeps the draft.
export const DRAFT_AUTOSAVE_MS = 400;

// Flush the latest composer text when the page is hidden or unloaded. Returns a detach function.
export function attachDraftFlush(get: () => { id: string; text: string }): () => void {
  if (typeof window === "undefined" || typeof document === "undefined") return () => {};
  const flush = () => {
    const { id, text } = get();
    writeDraft(id, text);
  };
  const onVis = () => { if (document.visibilityState === "hidden") flush(); };
  window.addEventListener("pagehide", flush);
  document.addEventListener("visibilitychange", onVis);
  return () => {
    window.removeEventListener("pagehide", flush);
    document.removeEventListener("visibilitychange", onVis);
  };
}
