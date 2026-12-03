import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiClientError, apiFetch, friendlyError } from "../../src/api/client";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

const AR = /[\u0600-\u06FF]/;

describe("error copy", () => {
  it("turns a failed fetch into a localized NETWORK_ERROR", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const err = await apiFetch("/x").catch((e) => e);
    expect(err).toBeInstanceOf(ApiClientError);
    expect(err.code).toBe("NETWORK_ERROR");
    expect(err.message).toMatch(AR);
    expect(err.message).not.toMatch(/fetch/i);
  });

  it("does not leak a JSON parse error when a proxy returns an HTML 502", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("<html>Bad Gateway</html>", { status: 502 })));
    const err = await apiFetch("/x").catch((e) => e);
    expect(err).toBeInstanceOf(ApiClientError);
    expect(err.status).toBe(502);
    expect(err.message).toMatch(AR);
    expect(err.message).not.toMatch(/token|JSON|<html/i);
  });

  it("replaces an unmapped English server message with Arabic copy by code or status", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ error: { code: "WEIRD", message: "Some internal detail" } }), { status: 409 })));
    const err = await apiFetch("/x").catch((e) => e);
    expect(err.message).toMatch(AR);
    expect(err.message).not.toContain("internal detail");
  });

  it("keeps Arabic messages the server already sent", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify({ error: { code: "X", message: "رسالة من الخادم" } }), { status: 400 })));
    const err = await apiFetch("/x").catch((e) => e);
    expect(err.message).toBe("رسالة من الخادم");
  });

  it("friendlyError maps non-API errors to safe text", () => {
    expect(friendlyError(new TypeError("Failed to fetch"))).toMatch(AR);
    expect(friendlyError(new Error("boom: stack detail"))).not.toContain("boom");
    const mic = Object.assign(new Error("Permission denied"), { name: "NotAllowedError" });
    expect(friendlyError(mic)).toMatch(AR);
    expect(friendlyError(new ApiClientError("A", "نص", 400))).toBe("نص");
  });
});
