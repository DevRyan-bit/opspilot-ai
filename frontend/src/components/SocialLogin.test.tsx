// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";
import { SocialLogin } from "./SocialLogin";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

function show(providers: unknown, url = "/login") {
  vi.stubGlobal("fetch", async () => new Response(JSON.stringify(providers)));
  render(<MemoryRouter initialEntries={[url]}><SocialLogin /></MemoryRouter>);
}

test("offers the configured providers", async () => {
  show([{ id: "github", name: "GitHub" }, { id: "microsoft", name: "Microsoft" }]);
  expect(await screen.findByRole("button", { name: "Continue with GitHub" })).toBeTruthy();
  expect(screen.getByRole("button", { name: "Continue with Microsoft or Outlook" })).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Continue with Google" })).toBeNull();
});

test("explains a failed sign-in without showing text from the URL", () => {
  show([], "/login?oauth_error=email_exists");
  expect(screen.getByRole("alert").textContent).toContain("connect this provider in Settings");
  cleanup();
  show([], "/login?oauth_error=call-this-number");
  expect(screen.getByRole("alert").textContent).toContain("could not complete");
});
