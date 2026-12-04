/**
 * Registers /sw.js in production builds only (caching dev assets would fight
 * Vite's HMR). Failures are swallowed: the app must work identically with no
 * service worker.
 *
 * W18: the worker takes over at once (skipWaiting + clients.claim), but the open page keeps
 * running the old JS bundle. When a controller change happens on a page that already had a
 * controller, the page is stale: announce it with the SW_UPDATE_EVENT so the app can offer a reload.
 */
export const SW_UPDATE_EVENT = "a30:sw-update";

type Container = Pick<ServiceWorkerContainer, "controller" | "addEventListener" | "removeEventListener">;

/** Calls onUpdate when a new worker takes control of a page that was already controlled. Returns a detach function. */
export function watchServiceWorkerUpdate(sw: Container, onUpdate: () => void): () => void {
  let hadController = !!sw.controller;
  const onChange = () => {
    if (hadController) onUpdate();
    hadController = true;
  };
  sw.addEventListener("controllerchange", onChange);
  return () => sw.removeEventListener("controllerchange", onChange);
}

/** The hashed entry bundle path (/assets/index-XXXX.js) referenced by an index.html text, or "". */
export function entryBundle(html: string): string {
  const m = /<script[^>]+src="([^"]*\/assets\/[^"]+\.js)"/i.exec(html);
  return m ? m[1] : "";
}

/**
 * Deploys change the hashed bundle but not /sw.js, so the worker never updates by itself.
 * Compare the bundle this page runs with the one the server's index.html now points to.
 */
export async function newBuildAvailable(doc: Document = document, fetchFn: typeof fetch = fetch): Promise<boolean> {
  const current = doc.querySelector('script[type="module"][src*="/assets/"]')?.getAttribute("src") || "";
  if (!current) return false;
  try {
    const res = await fetchFn(`/index.html?__a30v=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) return false;
    const next = entryBundle(await res.text());
    return !!next && next !== current;
  } catch {
    return false;
  }
}

export function registerServiceWorker(): void {
  if (!import.meta.env.PROD) return;
  if (typeof navigator === "undefined" || !("serviceWorker" in navigator)) return;
  watchServiceWorkerUpdate(navigator.serviceWorker, () => window.dispatchEvent(new Event(SW_UPDATE_EVENT)));
  window.addEventListener("load", () => {
    navigator.serviceWorker
      .register("/sw.js")
      .then((reg) => {
        const check = () => void newBuildAvailable().then((yes) => { if (yes) window.dispatchEvent(new Event(SW_UPDATE_EVENT)); });
        // First open after a deploy: the just-loaded shell may already be stale, so
        // check once shortly after load, not only on foregrounding.
        window.setTimeout(check, 4000);
        // Look for a new build whenever the tab comes back to the foreground.
        document.addEventListener("visibilitychange", () => {
          if (document.visibilityState !== "visible") return;
          void reg.update().catch(() => {});
          check();
        });
      })
      .catch(() => {
        // Unsupported scope, blocked by the browser, or offline first load:
        // the app still works, just without shell caching.
      });
  });
}
