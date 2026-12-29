// 샘플 영상 모음: 정적 파일 + 아이폰 재생에 필요한 구간 요청(Range) 처리
// 저장소에 넣지 않는 영상은 MEDIA(KV)에 둔다. 올리기·지우기는 열쇠가 있어야 하고, 여기에는 열쇠의 지문만 적는다.
const KEY_SHA256 = "337813a82edd01257b0e3f9b319e3b21954c59cc08a9f14f1755b319600aa527";
const NAME = /^\/(v\/[a-z0-9-]+\.mp4|p\/[a-z0-9-]+\.jpg)$/;
async function allowed(req) {
  const key = req.headers.get("x-key") || "";
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(key)));
  return [...d].map((x) => x.toString(16).padStart(2, "0")).join("") === KEY_SHA256;
}

export default {
  async fetch(req, env) {
    const path = new URL(req.url).pathname;
    if (req.method === "PUT" || req.method === "DELETE") {
      if (!NAME.test(path) || !(await allowed(req))) return new Response(null, { status: 403 });
      if (req.method === "DELETE") await env.MEDIA.delete(path);
      else await env.MEDIA.put(path, await req.arrayBuffer());
      return new Response("ok");
    }
    if (req.method !== "GET" && req.method !== "HEAD") return new Response(null, { status: 405 });
    const range = req.headers.get("range");
    const h = new Headers(req.headers);
    h.delete("range");
    const video = path.startsWith("/v/");
    if (video) { h.delete("if-none-match"); h.delete("if-modified-since"); }
    let res = await env.ASSETS.fetch(new Request(req.url, { method: video ? "GET" : req.method, headers: h, redirect: "manual" }));
    if (res.status === 404 && NAME.test(path)) {
      const body = await env.MEDIA.get(path, "arrayBuffer");
      if (body) res = new Response(body, { headers: { "Content-Type": video ? "video/mp4" : "image/jpeg", "Cache-Control": "public, max-age=3600", "Access-Control-Allow-Origin": "https://kmong.com" } });
    }
    const out = new Headers(res.headers);
    out.set("X-Robots-Tag", "noindex, nofollow");
    out.set("X-Content-Type-Options", "nosniff");
    if (!video || res.status !== 200) return new Response(res.body, { status: res.status, headers: out });
    const buf = await res.arrayBuffer();
    const size = buf.byteLength;
    out.set("Content-Type", "video/mp4");
    out.set("Accept-Ranges", "bytes");
    out.set("Cache-Control", res.headers.has("Access-Control-Allow-Origin") ? "public, max-age=3600" : "public, max-age=86400");
    const m = /^bytes=(\d*)-(\d*)$/.exec(range || "");
    let a = 0, b = size - 1, status = 200;
    if (m && (m[1] || m[2])) {
      if (m[1]) { a = +m[1]; if (m[2]) b = Math.min(+m[2], size - 1); }
      else a = Math.max(0, size - +m[2]);
      if (a > b) { out.set("Content-Range", `bytes */${size}`); out.delete("Content-Length"); return new Response(null, { status: 416, headers: out }); }
      status = 206;
      out.set("Content-Range", `bytes ${a}-${b}/${size}`);
    }
    out.set("Content-Length", String(b - a + 1));
    return new Response(req.method === "HEAD" ? null : new Uint8Array(buf, a, b - a + 1), { status, headers: out });
  },
};
