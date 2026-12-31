// @vitest-environment jsdom
import { afterEach, expect, test, vi } from "vitest";
import { api } from "./api";

afterEach(() => { vi.unstubAllGlobals(); localStorage.clear(); });

test("sends the stored token", async () => {
  const fetch = vi.fn(async (_url: string, _init: RequestInit) => new Response("[]", { status: 200 }));
  vi.stubGlobal("fetch", fetch);
  localStorage.setItem("access_token", "abc");
  await api.get("/applications");
  expect((fetch.mock.calls[0][1].headers as Headers).get("Authorization")).toBe("Bearer abc");
});

test("raises the server's error message", async () => {
  vi.stubGlobal("fetch", async () => new Response(JSON.stringify({ detail: "Nope" }), { status: 403 }));
  await expect(api.del("/applications/1")).rejects.toThrow("Nope");
});
