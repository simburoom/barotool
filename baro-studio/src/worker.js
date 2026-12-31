// 바로작업실 소개 페이지 한 장. 내용은 저장소가 아니라 PAGE(KV)에만 둔다. 올리기는 열쇠가 있어야 하고, 여기에는 열쇠의 지문만 적는다.
const KEY_SHA256 = "37791a672c3e6f4d766a3183acb15feb04fc014baaaf61d6f86a7c5c1d1dc908";
async function allowed(req) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(req.headers.get("x-key") || "")));
  return [...d].map((x) => x.toString(16).padStart(2, "0")).join("") === KEY_SHA256;
}
export default {
  async fetch(req, env) {
    const h = { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-cache", "X-Robots-Tag": "noindex, nofollow", "X-Content-Type-Options": "nosniff" };
    if (new URL(req.url).pathname !== "/") return new Response("없는 페이지입니다.", { status: 404, headers: h });
    if (req.method === "PUT") {
      if (!(await allowed(req))) return new Response(null, { status: 403 });
      await env.PAGE.put("index", await req.text());
      return new Response("ok");
    }
    if (req.method !== "GET" && req.method !== "HEAD") return new Response(null, { status: 405 });
    const page = await env.PAGE.get("index");
    return new Response(req.method === "HEAD" ? null : page || "준비 중입니다.", { headers: h });
  },
};
