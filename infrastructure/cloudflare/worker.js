// Publishes OpsPilot on a workers.dev address: every request goes to the frontend through a Workers VPC service named APP.
// See "Public address without a domain" in docs/deployment-guide.md.
export default {
  async fetch(request, env) {
    const { pathname, search } = new URL(request.url);
    try {
      const response = await env.APP.fetch(new Request(`http://127.0.0.1:5173${pathname}${search}`, request), { redirect: "manual" });
      // 502, 503 and 504 from the app itself pass through unchanged.
      return response;
    } catch (error) {
      console.error("OpsPilot is unreachable:", error.message);
      return new Response("OpsPilot is offline right now. Please try again later.\n", {
        status: 503,
        headers: { "Content-Type": "text/plain; charset=utf-8", "Retry-After": "300", "Cache-Control": "no-store" },
      });
    }
  },
};
