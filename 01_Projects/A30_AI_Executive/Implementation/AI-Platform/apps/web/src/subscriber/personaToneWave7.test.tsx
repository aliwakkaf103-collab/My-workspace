import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { I18nProvider } from "../i18n/I18nContext";
import { TRANSLATIONS } from "../i18n/translations";
import { PersonaToneSlider } from "./PersonaToneSlider";
import i18nContextSource from "../i18n/I18nContext.tsx?raw";

describe("PersonaToneSlider (P14)", () => {
  it("renders a 0-100 slider labelled in Arabic by default", () => {
    const html = renderToStaticMarkup(<I18nProvider><PersonaToneSlider /></I18nProvider>);
    expect(html).toContain('type="range"');
    expect(html).toContain('min="0"');
    expect(html).toContain('max="100"');
    expect(html).toContain(TRANSLATIONS.ar.personaToneLabel);
  });

  it("has AR + EN copy for label and hint", () => {
    for (const key of ["personaToneLabel", "personaToneHint"] as const) {
      expect(TRANSLATIONS.ar[key].length).toBeGreaterThan(2);
      expect(TRANSLATIONS.en[key].length).toBeGreaterThan(2);
    }
  });
});

describe("I18nContext server sync (W29)", () => {
  // vite ?raw import: assertions read the provider source without node:fs.
  const src = i18nContextSource;


  it("loads server prefs on mount and on the a30:auth login event", () => {
    expect(src).toContain('apiFetch<ServerPrefs>("/users/me/preferences")');
    expect(src).toContain('window.addEventListener("a30:auth", onAuth)');
  });

  it("pushes pref_lang and pref_theme to the server when they change", () => {
    expect(src).toContain('pushServerPref("pref_lang", next)');
    expect(src).toContain('pushServerPref("pref_theme", next)');
    expect(src).toContain('method: "PUT"');
  });
});
