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

describe("W22 autosave flush", () => {
  it("writes the latest text on pagehide and when hidden, and detaches", async () => {
    const { attachDraftFlush, DRAFT_AUTOSAVE_MS } = await import("./drafts");
    vi.stubGlobal("localStorage", fakeStorage());
    const win = new EventTarget();
    const doc = Object.assign(new EventTarget(), { visibilityState: "visible" });
    vi.stubGlobal("window", win);
    vi.stubGlobal("document", doc);
    setDraftScope("user-w22");
    let cur = { id: "c1", text: "typing..." };
    const detach = attachDraftFlush(() => cur);
    doc.dispatchEvent(new Event("visibilitychange")); // still visible: no write
    expect(readDraft("c1")).toBe("");
    win.dispatchEvent(new Event("pagehide"));
    expect(readDraft("c1")).toBe("typing...");
    cur = { id: "c2", text: "second" };
    doc.visibilityState = "hidden";
    doc.dispatchEvent(new Event("visibilitychange"));
    expect(readDraft("c2")).toBe("second");
    detach();
    cur = { id: "c3", text: "after detach" };
    win.dispatchEvent(new Event("pagehide"));
    expect(readDraft("c3")).toBe("");
    expect(DRAFT_AUTOSAVE_MS).toBeGreaterThan(0);
    vi.unstubAllGlobals();
  });
});
