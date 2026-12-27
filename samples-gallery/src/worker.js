// 샘플 영상 모음: 정적 파일 + 아이폰 재생에 필요한 구간 요청(Range) 처리
export default {
  async fetch(req, env) {
    if (req.method !== "GET" && req.method !== "HEAD") return new Response(null, { status: 405 });
    const range = req.headers.get("range");
    const h = new Headers(req.headers);
    h.delete("range");
    const video = new URL(req.url).pathname.startsWith("/v/");
    if (video) { h.delete("if-none-match"); h.delete("if-modified-since"); }
    const res = await env.ASSETS.fetch(new Request(req.url, { method: video ? "GET" : req.method, headers: h, redirect: "manual" }));
    const out = new Headers(res.headers);
    out.set("X-Robots-Tag", "noindex, nofollow");
    out.set("X-Content-Type-Options", "nosniff");
    if (!video || res.status !== 200) return new Response(res.body, { status: res.status, headers: out });
    const buf = await res.arrayBuffer();
    const size = buf.byteLength;
    out.set("Content-Type", "video/mp4");
    out.set("Accept-Ranges", "bytes");
    out.set("Cache-Control", "public, max-age=86400");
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
