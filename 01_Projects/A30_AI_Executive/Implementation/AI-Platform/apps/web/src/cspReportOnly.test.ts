// @vitest-environment node
// @ts-expect-error -- @types/node is not installed; vitest resolves node builtins fine
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { buildReportOnlyCsp } from "./csp";

// render.yaml ships a Content-Security-Policy-Report-Only header for the static host.
// Its value must stay in lockstep with buildReportOnlyCsp (the single source of truth),
// pointed at the production API origin. If this test fails after a csp.ts change,
// regenerate the header value and update render.yaml in the same commit.
describe("render.yaml CSP Report-Only header", () => {
  const yaml = readFileSync("../../render.yaml", "utf8");
  const expected = buildReportOnlyCsp({ apiOrigin: "https://a30-ai-platform-api.onrender.com" });

  it("pins the exact header value", () => {
    const block = /name: Content-Security-Policy-Report-Only\s*\n\s*value: "([^"]*)"/.exec(yaml);
    expect(block, "render.yaml is missing the CSP Report-Only header").not.toBeNull();
    expect(block![1]).toBe(expected);
  });

  it("never enforces (Report-Only only) and keeps script/style directives", () => {
    expect(expected).toContain("script-src 'self' 'unsafe-inline'");
    expect(expected).toContain("object-src 'none'");
    expect(expected).not.toContain("'sha256-"); // static headers cannot carry per-build hashes
    expect(yaml).not.toMatch(/name: Content-Security-Policy\s*\n\s*value: "default-src/); // no enforced header twin
  });
});
