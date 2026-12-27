// 한 사람의 아이폰으로만 급한 알림을 보내는 작은 서버. 열쇠는 저장소에 없고, 여기에는 지문(SHA-256)만 있다.
import KEYS from "./keys.json";
import icon from "./icon.png";
import { newVapid, pushOne } from "./push.js";
import { page, SW } from "./page.js";
const TIMES = 3, GAP = 3000, HOST = /^https:\/\/[a-z0-9-]+\.push\.apple\.com\//;
const HEAD = { "cache-control": "no-store", "x-robots-tag": "noindex, nofollow", "referrer-policy": "no-referrer" };
const J = (o, s = 200) => Response.json(o, { status: s, headers: HEAD });
const R = (b, type) => new Response(b, { headers: { ...HEAD, "content-type": type } });
const wait = ms => new Promise(r => setTimeout(r, ms));
const same = async (text, hash) => {
  const h = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)));
  return [...h].map(b => b.toString(16).padStart(2, "0")).join("") === hash;
};
async function vapid(env) {
  let v = await env.KV.get("vapid", "json");
  if (!v) { v = await newVapid(); await env.KV.put("vapid", JSON.stringify(v)); }
  return v;
}
// 연달아 세 번: 워치는 앱마다 진동을 다르게 할 수 없어서 횟수로 구별한다
async function ring(env, origin, m, delay = 0) {
  const sub = await env.KV.get("sub", "json");
  if (!sub) return { sent: 0, reason: "no-device" };
  const v = await vapid(env), id = crypto.randomUUID().slice(0, 8), codes = [];
  if (delay) await wait(delay);
  for (let n = 1; n <= TIMES; n++) {
    if (n > 1) await wait(GAP);
    const c = await pushOne(v, sub, JSON.stringify({ ...m, id, n, of: TIMES }), origin).catch(() => 0);
    codes.push(c);
    if (c === 404 || c === 410) { await env.KV.delete("sub"); return { sent: 0, reason: "device-gone", codes }; }
  }
  return { sent: codes.filter(c => c >= 200 && c < 300).length, codes };
}
export default {
  async fetch(req, env, ctx) {
    const u = new URL(req.url), post = req.method === "POST";
    if (u.pathname === "/send") {
      const key = (req.headers.get("authorization") || "").replace(/^Bearer /, "");
      if (!post || !(await same(key, KEYS.send))) return J({}, 404);
      const b = await req.json().catch(() => ({})), text = String(b.text || "").trim();
      if (!text || text.length > 60) return J({ error: "text 1-60" }, 400);
      const m = { text, url: /^https:\/\/claude\.ai\//.test(b.url || "") ? b.url : undefined };
      const old = (await env.KV.get("recent", "json")) || [];
      await env.KV.put("recent", JSON.stringify([{ ...m, at: Date.now() }, ...old].slice(0, 15)));
      const job = ring(env, u.origin, m);
      ctx.waitUntil(job);
      const r = await job;
      return J(r, r.sent ? 200 : 503);
    }
    const [, p, key, file] = u.pathname.split("/");
    if (p !== "p" || !key || !(await same(key, KEYS.open))) return J({}, 404);
    if (file === undefined) return Response.redirect(`${u.origin}/p/${key}/`, 302);
    if (!post) {
      if (file === "") return R(page((await vapid(env)).pub), "text/html; charset=utf-8");
      if (file === "sw.js") return R(SW, "text/javascript; charset=utf-8");
      if (file === "icon.png") return R(icon, "image/png");
      if (file === "manifest.json") return J({ name: "급한 알림", short_name: "급한 알림", lang: "ko", start_url: `/p/${key}/`, scope: `/p/${key}/`, display: "standalone", background_color: "#f6f4ef", theme_color: "#f6f4ef", icons: [{ src: "icon.png", sizes: "512x512", type: "image/png" }] });
      if (file === "recent") return J((await env.KV.get("recent", "json")) || []);
      return J({}, 404);
    }
    if (file === "sub") {
      const s = await req.json().catch(() => ({}));
      if (!HOST.test(s.endpoint || "") || s.endpoint.length > 600 || !s.keys?.p256dh || !s.keys?.auth) return J({}, 400);
      const old = await env.KV.get("sub", "json");
      if (old?.endpoint !== s.endpoint) await env.KV.put("sub", JSON.stringify({ endpoint: s.endpoint, keys: { p256dh: s.keys.p256dh, auth: s.keys.auth } }));
      return J({ ok: true });
    }
    if (file === "test") { ctx.waitUntil(ring(env, u.origin, { text: "시험 알림이에요. 세 번 울렸나요?" }, 10000)); return J({ ok: true }); }
    return J({}, 404);
  },
};
