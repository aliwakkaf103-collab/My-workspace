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

// Guards the copy-consistency pass: same term for the same concept, correct
// gender agreement, and objective spelling fixes. Values asserted exactly so a
// regression fails loudly.
describe("Arabic copy: consistency pass", () => {
  const ar = TRANSLATIONS.ar;

  it("uses one term per concept", () => {
    // revoke authorization = تفويض everywhere (socRevokeAsset, integrationRevoke)
    expect(ar.confirmRevokeAssetMsg).toContain("تفويض");
    expect(ar.confirmRevokeAssetMsg).not.toContain("اعتماد");
    // LLM tokens = التوكنات (رموز is reserved for invite/verification codes)
    expect(ar.budgetTokens).toBe("التوكنات");
    // memory extraction = استخراج (matches purposeMemoryExtraction)
    expect(ar.taskTypeMemoryExtraction).toContain("استخراج");
    // filter = تصفية (matches approvalFilterLabel)
    expect(ar.noApprovalsForFilter).toContain("التصفية");
    // cost = التكلفة (matches budgetCost, subUsageColCost)
    expect(ar.usageColCost).toContain("التكلفة");
    // workspace = مساحة العمل (matches workspaceName, authSlugInvalid)
    expect(ar.workspaceSlug).toContain("مساحة العمل");
  });

  it("gender agreement", () => {
    expect(ar.subAgentsEmpty).toBe("لا يوجد وكلاء بعد."); // وكلاء masculine
    expect(ar.skillRunsEmpty).toContain("لا توجد تشغيلات"); // تشغيلات feminine plural
    expect(ar.inviteExpired).toBe("منتهي الصلاحية"); // رمز masculine
    expect(ar.inviteUsedUp).toBe("مستنفد");
    expect(ar.inviteActiveLabel).toBe("فعّال");
  });

  it("spelling", () => {
    expect(ar.statusBounced).toBe("مرتد"); // participle, not the verb ارتد
    expect(ar.liveNow).toContain("يتحدّث"); // updates, not يتحدث (speaks)
    expect(ar.docStatusProcessing).toBe("قيد المعالجة"); // يتعالج = is being treated
    expect(ar.confirmRevokeDeviceMsg).toContain("فورًا"); // tanwin, matches sibling dialog
  });

  it("inviteActiveLabel exists in both languages", () => {
    expect(TRANSLATIONS.en.inviteActiveLabel).toBe("Active");
  });
});
