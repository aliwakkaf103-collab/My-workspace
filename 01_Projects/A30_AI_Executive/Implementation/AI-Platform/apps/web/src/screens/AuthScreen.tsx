import React, { useState } from "react";
import { apiFetch, ApiClientError } from "../api/client";
import { Button, Card, StateBanner } from "../components/ui";
import { useI18n } from "../i18n/I18nContext";

type AuthMode = "login" | "register" | "reset";

function toWorkspaceSlug(value: string): string {
  return value
    .normalize("NFKD")
    .toLowerCase()
    .replace(/[\\u0300-\\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 64);
}

export function AuthScreen({ onAuthenticated }: { onAuthenticated: () => void }) {
  const { t, lang, setLang } = useI18n();
  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [tenantName, setTenantName] = useState("");
  const [tenantSlug, setTenantSlug] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);
    try {
      if (mode === "login") {
        await apiFetch("/auth/session", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        setPassword("");
        onAuthenticated();
      } else if (mode === "register") {
        const normalizedSlug = toWorkspaceSlug(tenantSlug || tenantName);
        if (normalizedSlug.length < 2) {
          setError(lang === "ar"
            ? "معرّف مساحة العمل يجب أن يحتوي على حرفين إنجليزيين صغيرين على الأقل أو أرقام، ويمكن استخدام الشرطة (-)."
            : "Workspace slug must contain at least two lowercase English letters or numbers; hyphens are allowed.");
          return;
        }
        await apiFetch("/auth/register", {
          method: "POST",
          body: JSON.stringify({
            email,
            password,
            display_name: displayName,
            tenant_name: tenantName,
            tenant_slug: normalizedSlug,
          }),
        });
        setSuccess(t("authLoginTitle"));
        setMode("login");
      }
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError(t("offlineRetry"));
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", padding: 24 }}>
      <div style={{ width: "100%", maxWidth: 440 }}>
        <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: 12 }}>
          <Button variant="secondary" onClick={() => setLang(lang === "ar" ? "en" : "ar")}>
            {lang === "ar" ? "English (LTR)" : "العربية (RTL)"}
          </Button>
        </div>
        <Card title={mode === "login" ? t("authLoginTitle") : mode === "register" ? t("authRegisterTitle") : t("authResetTitle")}>
          {error && <StateBanner tone="error" message={error} />}
          {success && <StateBanner tone="success" message={success} />}

          {mode === "reset" ? (
            <div>
              <p style={{ color: "var(--text-secondary)" }}>{t("authResetNotice")}</p>
              <Button variant="secondary" onClick={() => setMode("login")}>{t("signIn")}</Button>
            </div>
          ) : (
            <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              {mode === "register" && (
                <>
                  <label>
                    <span>{t("displayName")}</span>
                    <input className="input" required value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
                  </label>
                  <label>
                    <span>{t("workspaceName")}</span>
                    <input className="input" required value={tenantName} onChange={(e) => { setTenantName(e.target.value); setTenantSlug(toWorkspaceSlug(e.target.value)); }} />
                  </label>
                  <label>
                    <span>{t("workspaceSlug")}</span>
                    <input className="input" dir="ltr" required minLength={2} maxLength={64} pattern="[a-z0-9]+(?:-[a-z0-9]+)*" value={tenantSlug} onChange={(e) => setTenantSlug(toWorkspaceSlug(e.target.value))} />
                  </label>
                </>
              )}
              <label>
                <span>{t("email")}</span>
                <input className="input" dir="ltr" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
              </label>
              <label>
                <span>{t("password")}</span>
                <input className="input" dir="ltr" type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
              </label>
              <Button type="submit" disabled={loading}>
                {mode === "login" ? t("signIn") : t("register")}
              </Button>
            </form>
          )}

          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 14, fontSize: 13 }}>
            <button type="button" className="nav-item" style={{ width: "auto", padding: 4 }} onClick={() => setMode(mode === "login" ? "register" : "login")}>
              {mode === "login" ? t("authRegisterTitle") : t("authLoginTitle")}
            </button>
            <button type="button" className="nav-item" style={{ width: "auto", padding: 4 }} onClick={() => setMode("reset")}>
              {t("authResetTitle")}
            </button>
          </div>
        </Card>
      </div>
    </div>
  );
}
