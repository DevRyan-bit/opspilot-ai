import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { Monitoring } from "./Monitoring";

function serve(infrastructure: object) {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    const body = url.endsWith("/monitoring/health") ? { providers: { prometheus: "up", loki: "down" } } : { infrastructure };
    return new Response(JSON.stringify(body), { status: 200 });
  }));
}

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

test("shows which service is down", async () => {
  serve({ status: "failing", message: "Unhealthy: sample-app", services: [{ name: "backend", up: true }, { name: "sample-app", up: false }] });
  render(<Monitoring />);
  expect((await screen.findByText("sample-app")).parentElement?.textContent).toContain("down");
  expect(screen.getByText("backend").parentElement?.textContent).toContain("up");
});

test("says so when Prometheus is unreachable", async () => {
  serve({ status: "unknown", message: "Prometheus is not reachable.", services: [] });
  render(<Monitoring />);
  expect((await screen.findAllByText("Prometheus is not reachable.")).length).toBeGreaterThan(0);
});
