import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./styles/global.css";
import { initializePostHog } from "./analytics";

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

captureResetTokenBeforeAnalytics();

async function bootstrap() {
  await initializePostHog();
  ReactDOM.createRoot(document.getElementById("root")!).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>,
  );
}

void bootstrap();
