import { describe, expect, it } from "vitest";
import core from "./CoreScreens.tsx?raw";

// BudgetBar prints USD inside RTL text. Spend goes through the shared formatUsd
// helper (4 digits, unchanged finite output); a non-finite limit shows as 0
// instead of "$NaN".
describe("BudgetBar money", () => {
  it("renders spend via formatUsd and guards a non-finite limit", () => {
    const i = core.indexOf("function BudgetBar");
    const seg = core.slice(i, i + 1200);
    expect(seg).toContain("{formatUsd(spend, 4)}");
    expect(seg).toContain("Number.isFinite(limit) ? limit : 0");
    expect(seg).not.toContain("${spend.toFixed(4)}");
  });
});
