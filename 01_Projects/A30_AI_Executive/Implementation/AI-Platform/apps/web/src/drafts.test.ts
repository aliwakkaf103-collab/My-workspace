import { beforeEach, describe, expect, it, vi } from "vitest";
import { purgeDrafts, readDraft, removeDraft, setDraftScope, writeDraft } from "./drafts";

function fakeStorage() {
  const m = new Map<string, string>();
  return {
    get length() { return m.size; },
    key: (i: number) => [...m.keys()][i] ?? null,
    getItem: (k: string) => (m.has(k) ? m.get(k)! : null),
    setItem: (k: string, v: string) => { m.set(k, String(v)); },
    removeItem: (k: string) => { m.delete(k); },
    clear: () => m.clear(),
  };
}

describe("drafts are scoped per account", () => {
  beforeEach(() => {
    vi.stubGlobal("localStorage", fakeStorage());
    setDraftScope("");
  });

  it("same account keeps its draft", () => {
    setDraftScope("user-a");
    writeDraft("new", "hello draft");
    expect(readDraft("new")).toBe("hello draft");
    setDraftScope("");
    setDraftScope("user-a");
    expect(readDraft("new")).toBe("hello draft");
  });

  it("a different account starts empty, also after logout purge", () => {
    setDraftScope("user-a");
    writeDraft("new", "private text");
    writeDraft("conv-1", "other");
    setDraftScope("user-b");
    expect(readDraft("new")).toBe("");
    expect(readDraft("conv-1")).toBe("");
    purgeDrafts();
    setDraftScope("user-a");
    expect(readDraft("new")).toBe("");
  });

  it("legacy unscoped keys are never adopted", () => {
    localStorage.setItem("a30_conv_draft_new", "legacy text");
    setDraftScope("user-b");
    expect(readDraft("new")).toBe("");
    purgeDrafts(true);
    expect(localStorage.getItem("a30_conv_draft_new")).toBeNull();
  });

  it("startup purge keeps scoped drafts", () => {
    setDraftScope("user-a");
    writeDraft("new", "keep me");
    purgeDrafts(true);
    expect(readDraft("new")).toBe("keep me");
  });

  it("no known user means nothing is read or written", () => {
    writeDraft("new", "x");
    expect(readDraft("new")).toBe("");
    expect(localStorage.length).toBe(0);
  });

  it("removeDraft clears only this account's key", () => {
    setDraftScope("user-a");
    writeDraft("new", "a");
    setDraftScope("user-b");
    writeDraft("new", "b");
    removeDraft("new");
    expect(readDraft("new")).toBe("");
    setDraftScope("user-a");
    expect(readDraft("new")).toBe("a");
  });
});
