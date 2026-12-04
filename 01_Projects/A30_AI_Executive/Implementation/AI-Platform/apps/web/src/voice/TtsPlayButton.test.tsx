// @vitest-environment jsdom
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { I18nProvider } from "../i18n/I18nContext";
import { TtsPlayButton } from "./TtsPlayButton";

describe("TtsPlayButton", () => {
  it("renders a visible text label next to the icon and keeps the aria-label", () => {
    const html = renderToStaticMarkup(<I18nProvider><TtsPlayButton text="hi" /></I18nProvider>);
    expect(html).toContain('class="voice-play-label"');
    expect(html).toContain("aria-label=");
    expect(html).toContain('class="voice-play-btn"');
  });
});
