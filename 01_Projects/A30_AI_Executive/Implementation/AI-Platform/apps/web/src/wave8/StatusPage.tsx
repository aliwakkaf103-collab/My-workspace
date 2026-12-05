import React, { useCallback, useEffect, useState } from "react";
import { I18nProvider, useI18n } from "../i18n/I18nContext";

type State = { kind: "loading" } | { kind: "open" } | { kind: "frozen" } | { kind: "down" };

/** Pure: what the public status payload means. Anything but a clear boolean is "down". */
export function statusFromPayload(payload: unknown): State {
  const data = (payload as { data?: { frozen?: unknown } } | null)?.data;
  if (!data || typeof data.frozen !== "boolean") return { kind: "down" };
  return data.frozen ? { kind: "frozen" } : { kind: "open" };
}

function StatusInner() {
  const { t, lang, dir } = useI18n();
  const [state, setState] = useState<State>({ kind: "loading" });
  const [checkedAt, setCheckedAt] = useState<Date | null>(null);

  const check = useCallback(async () => {
    setState({ kind: "loading" });
    const base = (import.meta.env.VITE_API_URL || "/api/v1").replace(/\/+$/, "");
    try {
      const res = await fetch(`${base}/public/status`, { cache: "no-store" });
      setState(res.ok ? statusFromPayload(await res.json()) : { kind: "down" });
    } catch {
      setState({ kind: "down" });
    }
    setCheckedAt(new Date());
  }, []);

  useEffect(() => {
    void check();
  }, [check]);

  const pageTitle = t("w8StatusTitle");
  useEffect(() => {
    document.title = `${pageTitle} · A30`;
  }, [pageTitle]);

  const message = state.kind === "open" ? t("w8StatusOpen") : state.kind === "frozen" ? t("w8StatusFrozen") : state.kind === "down" ? t("w8StatusUnreachable") : t("w8StatusChecking");
  const time = checkedAt ? checkedAt.toLocaleTimeString(lang === "ar" ? "ar-u-nu-latn" : "en-GB", { hour: "2-digit", minute: "2-digit" }) : "";
  return (
    <main className="w8-fullpage" dir={dir} lang={lang} data-testid="status-page">
      <div className="w8-fullpage-card">
        <h1 className="w8-fullpage-title">{t("w8StatusTitle")}</h1>
        <p className={`w8-status w8-status-${state.kind}`} role="status" aria-live="polite" data-testid="status-message">
          <span className="w8-status-dot" aria-hidden="true" />
          <span>{message}</span>
        </p>
        {time && <p className="w8-fullpage-body">{t("w8StatusChecked")}: <bdi dir="ltr">{time}</bdi></p>}
        <div className="w8-fullpage-actions">
          <button type="button" className="btn btn-primary" onClick={() => void check()} disabled={state.kind === "loading"}>{t("w8StatusRefresh")}</button>
          <a className="btn btn-secondary" href="/">{t("w8GoHome")}</a>
        </div>
      </div>
    </main>
  );
}

export function StatusPage() {
  return (
    <I18nProvider>
      <StatusInner />
    </I18nProvider>
  );
}
