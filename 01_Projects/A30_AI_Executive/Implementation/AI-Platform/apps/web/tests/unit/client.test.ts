import { afterEach, describe, expect, it, vi } from "vitest";
import { apiFetch } from "../../src/api/client";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("apiFetch", () => {
  it("uses the same-origin API fallback and includes session credentials", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ data: { status: "ok" } }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(apiFetch<{ status: string }>("/health")).resolves.toEqual({ status: "ok" });

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/health",
      expect.objectContaining({ credentials: "include" }),
    );
  });

  it("preserves structured API error codes and HTTP status", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ error: { code: "NOT_FOUND", message: "Missing" } }), {
          status: 404,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );

    await expect(apiFetch("/missing")).rejects.toMatchObject({
      code: "NOT_FOUND",
      status: 404,
      message: "Missing",
    });
  });
});

describe("bearer token fallback (cross-site cookie blocking)", () => {
  function stubStorage(initial: Record<string, string> = {}) {
    const store = new Map(Object.entries(initial));
    const storage = {
      getItem: (k: string) => (store.has(k) ? store.get(k)! : null),
      setItem: (k: string, v: string) => void store.set(k, String(v)),
      removeItem: (k: string) => void store.delete(k),
      clear: () => store.clear(),
    };
    vi.stubGlobal("localStorage", storage);
    vi.stubGlobal("document", { cookie: "" });
    return store;
  }

  it("sends Authorization: Bearer when an access token is stored", async () => {
    stubStorage({ a30_access_token: "access-123" });
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ data: { status: "ok" } }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await apiFetch("/me");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/me",
      expect.objectContaining({
        headers: expect.objectContaining({ Authorization: "Bearer access-123" }),
      }),
    );
  });

  it("refreshes with the stored refresh token body and stores rotated tokens", async () => {
    const store = stubStorage({ a30_access_token: "old-access", a30_refresh_token: "refresh-456" });
    const fetchMock = vi
      .fn()
      // Original request: rejected (expired access token)
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ error: { code: "UNAUTHENTICATED", message: "Invalid or expired token" } }), {
          status: 401,
          headers: { "Content-Type": "application/json" },
        }),
      )
      // Refresh: succeeds and rotates the tokens in the body
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({ data: { access_token: "new-access", refresh_token: "new-refresh", csrf_token: "new-csrf" } }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        ),
      )
      // Retried original request with the rotated access token
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ data: { user: "me" } }), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);

    await expect(apiFetch("/me")).resolves.toEqual({ user: "me" });

    expect(fetchMock).toHaveBeenCalledTimes(3);
    const refreshCall = fetchMock.mock.calls[1];
    expect(refreshCall[0]).toBe("/api/v1/auth/refresh");
    expect(JSON.parse(String(refreshCall[1]?.body))).toEqual({ refresh_token: "refresh-456" });
    expect(store.get("a30_access_token")).toBe("new-access");
    expect(store.get("a30_refresh_token")).toBe("new-refresh");
    const retryCall = fetchMock.mock.calls[2];
    expect(retryCall[1]?.headers).toMatchObject({ Authorization: "Bearer new-access" });
  });
});
