// @vitest-environment jsdom
import { afterEach, describe, expect, it } from "vitest";
import { clearAuthTokens, clearSessionHint, hasSessionHint, storeAuthTokens } from "../../src/api/client";

afterEach(() => {
  clearAuthTokens();
  clearSessionHint();
});

describe("hasSessionHint boot gate", () => {
  it("is false on a fresh browser (no hint cookie, no stored tokens)", () => {
    expect(hasSessionHint()).toBe(false);
  });

  it("is true when the API set the hint cookie (cookie-based session)", () => {
    document.cookie = "a30_session_hint=1; Path=/";
    expect(hasSessionHint()).toBe(true);
  });

  it("is true on stored Bearer tokens alone (third-party cookies blocked path)", () => {
    storeAuthTokens({ refresh_token: "rt" });
    expect(hasSessionHint()).toBe(true);
  });

  it("clearSessionHint drops the cookie", () => {
    document.cookie = "a30_session_hint=1; Path=/";
    clearSessionHint();
    expect(hasSessionHint()).toBe(false);
  });
});
