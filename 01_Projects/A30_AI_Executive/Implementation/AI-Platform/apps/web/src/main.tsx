import React from "react";
import ReactDOM from "react-dom/client";
import "./styles/global.css";
import "./styles/wave8.css";
import { Wave8Root } from "./wave8/Root";
import { initializePostHog } from "./analytics";
import { registerServiceWorker } from "./pwa/registerServiceWorker";

function captureResetTokenBeforeAnalytics(): void {
  const fragment = window.location.hash;
  const query = fragment.includes("?") ? fragment.slice(fragment.indexOf("?") + 1) : "";
  const token = new URLSearchParams(query).get("token");
  if (!token) return;

  const resetWindow = window as Window & { __A30_PASSWORD_RESET_TOKEN__?: string };
  resetWindow.__A30_PASSWORD_RESET_TOKEN__ = token;
  // Strip the one-time credential before PostHog initializes or captures a page view.
  window.history.replaceState(null, document.title, window.location.pathname + window.location.search);
}

function captureGoogleHandoffBeforeAnalytics(): void {
  const params = new URLSearchParams(window.location.search);
  const ticket = params.get("gt");
  const gErr = params.get("google_error");
  if (!ticket && !gErr) return;
  const gw = window as Window & { __A30_GOOGLE_TICKET__?: string; __A30_GOOGLE_ERROR__?: string };
  if (ticket) gw.__A30_GOOGLE_TICKET__ = ticket;
  if (gErr) gw.__A30_GOOGLE_ERROR__ = gErr;
  // Strip the one-time ticket before PostHog initializes or captures a page view.
  window.history.replaceState(null, document.title, window.location.pathname + window.location.hash);
}

captureResetTokenBeforeAnalytics();
captureGoogleHandoffBeforeAnalytics();
registerServiceWorker();

async function bootstrap() {
  await initializePostHog();
  ReactDOM.createRoot(document.getElementById("root")!).render(
    <React.StrictMode>
      <Wave8Root />
    </React.StrictMode>,
  );
}

void bootstrap();
