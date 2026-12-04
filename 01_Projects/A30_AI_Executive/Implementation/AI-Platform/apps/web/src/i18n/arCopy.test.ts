import { describe, expect, it } from "vitest";
import { TRANSLATIONS } from "./translations";

// Guards the Arabic copy fixes from the AR wording-leftovers pass: plain
// English words that leaked into ar strings must stay translated. Brand and
// code identifiers (MITRE, Docker, MITRE ATT&CK, allowed_tools, ...) are
// allowed to stay Latin; these four keys had real plain-word leftovers.
describe("Arabic copy: no plain-English leftovers in fixed keys", () => {
  it("promptPlaceholder no longer names the Planner in Latin", () => {
    expect(TRANSLATIONS.ar.promptPlaceholder).not.toMatch(/Planner/);
    expect(TRANSLATIONS.ar.promptPlaceholder).toContain("المخطّط");
  });

  it("workspaceSlug drops the English word slug", () => {
    expect(TRANSLATIONS.ar.workspaceSlug).not.toMatch(/[A-Za-z]/);
  });

  it("sfStep2 drops the English word manifest", () => {
    expect(TRANSLATIONS.ar.sfStep2).not.toMatch(/[A-Za-z]/);
  });

  it("sfErrDOCKER_SOCKET keeps only the Docker brand in Latin", () => {
    const v = TRANSLATIONS.ar.sfErrDOCKER_SOCKET;
    expect(v).not.toMatch(/socket/i);
    expect(v.replace(/Docker/g, "")).not.toMatch(/[A-Za-z]/);
  });

  it("en strings for the same keys are unchanged in meaning", () => {
    expect(TRANSLATIONS.en.promptPlaceholder).toContain("Planner");
    expect(TRANSLATIONS.en.workspaceSlug).toBe("Workspace Slug");
    expect(TRANSLATIONS.en.sfStep2).toContain("manifest");
  });
});
