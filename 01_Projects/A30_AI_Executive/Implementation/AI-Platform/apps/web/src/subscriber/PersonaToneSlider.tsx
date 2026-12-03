import React, { useEffect, useState } from "react";
import { apiFetch } from "../api/client";
import { useI18n } from "../i18n/I18nContext";

type ServerPrefs = { pref_lang: string | null; pref_theme: string | null; persona_tone: number | null };

/**
 * P14: persona tone slider, stored per user via /users/me/preferences
 * (0-100). It only tunes how replies sound; the Levantine/MSA persona copy
 * itself is untouched.
 */
export function PersonaToneSlider() {
  const { t } = useI18n();
  const [tone, setTone] = useState<number>(50);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    let cancelled = false;
    apiFetch<ServerPrefs>("/users/me/preferences")
      .then((prefs) => {
        if (cancelled) return;
        if (typeof prefs.persona_tone === "number") setTone(prefs.persona_tone);
        setLoaded(true);
      })
      .catch(() => setLoaded(true));
    return () => {
      cancelled = true;
    };
  }, []);

  function save(value: number) {
    void apiFetch("/users/me/preferences", { method: "PUT", body: JSON.stringify({ key: "persona_tone", value: String(value) }) }).catch(() => undefined);
  }

  return (
    <div>
      <div style={{ marginBottom: 6 }}>{t("personaToneLabel")}</div>
      <input
        type="range"
        min={0}
        max={100}
        step={1}
        value={tone}
        disabled={!loaded}
        aria-label={t("personaToneLabel")}
        onChange={(e) => setTone(Number(e.target.value))}
        onPointerUp={() => save(tone)}
        onBlur={() => save(tone)}
        style={{ width: "100%" }}
      />
      <div className="muted" style={{ fontSize: 12 }}>{t("personaToneHint")}</div>
    </div>
  );
}
