import React, { createContext, useContext, useEffect, useState } from "react";
import { Lang, TRANSLATIONS, TranslationKey } from "./translations";

export type Theme = "day" | "night";

interface I18nContextValue {
  lang: Lang;
  dir: "rtl" | "ltr";
  theme: Theme;
  setLang: (lang: Lang) => void;
  setTheme: (theme: Theme) => void;
  t: (key: TranslationKey) => string;
}

const I18nContext = createContext<I18nContextValue | null>(null);

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<Lang>(() => {
    const saved = typeof window !== "undefined" ? window.localStorage.getItem("ai_pref_lang") : null;
    return saved === "en" ? "en" : "ar";
  });
  const [theme, setThemeState] = useState<Theme>(() => {
    const saved = typeof window !== "undefined" ? window.localStorage.getItem("ai_pref_theme") : null;
    if (saved === "day" || saved === "light") return "day";
    if (saved === "night" || saved === "dark") return "night";
    // OS preference is only the default until the user picks explicitly.
    const prefersDark = typeof window !== "undefined" && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    return prefersDark ? "night" : "day";
  });

  const dir: "rtl" | "ltr" = lang === "ar" ? "rtl" : "ltr";

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = dir;
    window.localStorage.setItem("ai_pref_lang", lang);
  }, [lang, dir]);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    // Keep the browser/PWA chrome colour in step with the chosen theme.
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "night" ? "#0d1117" : "#1e3a5f");
  }, [theme]);

  const value: I18nContextValue = {
    lang,
    dir,
    theme,
    setLang: setLangState,
    setTheme: (next: Theme) => {
      window.localStorage.setItem("ai_pref_theme", next);
      setThemeState(next);
    },
    t: (key: TranslationKey) => TRANSLATIONS[lang][key],
  };

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18nContextValue {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n must be used within I18nProvider");
  return ctx;
}
