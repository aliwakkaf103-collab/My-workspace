import React, { createContext, useContext, useEffect, useState } from "react";
import { Lang, TRANSLATIONS, TranslationKey } from "./translations";

export type Theme = "dark" | "light";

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
    return saved === "light" ? "light" : "dark";
  });

  const dir: "rtl" | "ltr" = lang === "ar" ? "rtl" : "ltr";

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = dir;
    window.localStorage.setItem("ai_pref_lang", lang);
  }, [lang, dir]);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    window.localStorage.setItem("ai_pref_theme", theme);
  }, [theme]);

  const value: I18nContextValue = {
    lang,
    dir,
    theme,
    setLang: setLangState,
    setTheme: setThemeState,
    t: (key: TranslationKey) => TRANSLATIONS[lang][key],
  };

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18nContextValue {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n must be used within I18nProvider");
  return ctx;
}
