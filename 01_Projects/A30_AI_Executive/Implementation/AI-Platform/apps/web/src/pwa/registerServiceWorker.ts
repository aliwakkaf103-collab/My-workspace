/**
 * Registers /sw.js in production builds only (caching dev assets would fight
 * Vite's HMR). Failures are swallowed: the app must work identically with no
 * service worker.
 */
export function registerServiceWorker(): void {
  if (!import.meta.env.PROD) return;
  if (typeof navigator === "undefined" || !("serviceWorker" in navigator)) return;
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch(() => {
      // Unsupported scope, blocked by the browser, or offline first load:
      // the app still works, just without shell caching.
    });
  });
}
