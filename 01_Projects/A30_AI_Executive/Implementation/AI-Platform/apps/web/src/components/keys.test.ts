import { describe, expect, it } from "vitest";
import { isPlainEnterSubmit } from "./keys";

describe("isPlainEnterSubmit", () => {
  it("submits on plain Enter", () => {
    expect(isPlainEnterSubmit({ key: "Enter" })).toBe(true);
  });
  it("does not submit on Shift+Enter or other keys", () => {
    expect(isPlainEnterSubmit({ key: "Enter", shiftKey: true })).toBe(false);
    expect(isPlainEnterSubmit({ key: "a" })).toBe(false);
  });
  it("does not submit while an IME composition is active", () => {
    expect(isPlainEnterSubmit({ key: "Enter", isComposing: true })).toBe(false);
    expect(isPlainEnterSubmit({ key: "Enter", nativeEvent: { isComposing: true } })).toBe(false);
    expect(isPlainEnterSubmit({ key: "Enter", keyCode: 229 })).toBe(false);
  });
});
