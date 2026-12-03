import React from "react";
import { readFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { I18nProvider } from "../../src/i18n/I18nContext";
import { StateBanner } from "../../src/components/ui";

const source = readFileSync("src/screens/AuthScreen.tsx", "utf8");

describe("auth form accessibility (W06)", () => {
  it("every label in the source has a matching input id", () => {
    const fors = [...source.matchAll(/htmlFor="([^"]+)"/g)].map((m) => m[1]);
    expect(fors.length).toBe(10);
    expect(new Set(fors).size).toBe(10);
    for (const id of fors) expect(source).toContain(`id="${id}"`);
    expect(source.match(/<label>/g)).toBeNull();
  });
  it("points every input at the error message through aria-describedby", () => {
    const inputs = source.match(/<input /g)?.length ?? 0;
    const described = source.match(/aria-describedby=\{error \? "auth-error" : undefined\}/g)?.length ?? 0;
    expect(inputs).toBe(10);
    expect(described).toBe(inputs);
    expect(source).toContain('<StateBanner tone="error" message={error} id="auth-error" />');
  });
  it("StateBanner exposes the id on its alert element", () => {
    const html = renderToStaticMarkup(<I18nProvider><StateBanner tone="error" message="x" id="auth-error" /></I18nProvider>);
    expect(html).toMatch(/<div id="auth-error" role="alert"/);
  });
});
