import { describe, expect, it } from "vitest";
import html from "../index.html?raw";

describe("web font loading", () => {
  it("does not block first paint and keeps display=swap and a noscript fallback", () => {
    const link = html.match(/<link[^>]*fonts\.googleapis\.com\/css2[^>]*>/s)?.[0] ?? "";
    expect(link).toContain("display=swap");
    expect(link).toContain('media="print"');
    expect(link).toContain("onload=");
    expect(html).toMatch(/<noscript>[\s\S]*fonts\.googleapis\.com\/css2[\s\S]*<\/noscript>/);
    expect(html).toContain('rel="preconnect" href="https://fonts.gstatic.com"');
  });
});
