import test from "node:test";
import assert from "node:assert/strict";
import crypto from "node:crypto";
import { pushOne, newVapid, b64u, unb } from "../src/push.js";
// 받는 쪽(아이폰)이 하는 계산을 node:crypto 로 따로 해서 풀리는지, 서명이 맞는지 본다
test("암호화한 알림이 받는 쪽에서 풀리고 서명이 맞다", async () => {
  const phone = crypto.createECDH("prime256v1"); phone.generateKeys();
  const auth = crypto.randomBytes(16), v = await newVapid(), text = JSON.stringify({ text: "확인할 일이 있어요" });
  let got; const real = globalThis.fetch;
  globalThis.fetch = async (url, o) => { got = o; return new Response(null, { status: 201 }); };
  const code = await pushOne(v, { endpoint: "https://web.push.apple.com/x", keys: { p256dh: b64u(phone.getPublicKey()), auth: b64u(auth) } }, text, "https://example.com");
  globalThis.fetch = real;
  assert.equal(code, 201);
  const b = Buffer.from(got.body), salt = b.subarray(0, 16), n = b[20], as = b.subarray(21, 21 + n), data = b.subarray(21 + n);
  const h = (s, k, i, l) => Buffer.from(crypto.hkdfSync("sha256", k, s, i, l));
  const ikm = h(auth, phone.computeSecret(as), Buffer.concat([Buffer.from("WebPush: info\0"), phone.getPublicKey(), as]), 32);
  const d = crypto.createDecipheriv("aes-128-gcm", h(salt, ikm, "Content-Encoding: aes128gcm\0", 16), h(salt, ikm, "Content-Encoding: nonce\0", 12));
  d.setAuthTag(data.subarray(-16));
  const out = Buffer.concat([d.update(data.subarray(0, -16)), d.final()]);
  assert.equal(out.at(-1), 2);
  assert.equal(out.subarray(0, -1).toString(), text);
  const [, jwt, pub] = got.headers.authorization.match(/^vapid t=(.+), k=(.+)$/), [a, c, s] = jwt.split(".");
  const k = await crypto.subtle.importKey("raw", unb(pub), { name: "ECDSA", namedCurve: "P-256" }, false, ["verify"]);
  assert.ok(await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, k, unb(s), Buffer.from(a + "." + c)));
  assert.equal(JSON.parse(Buffer.from(unb(c))).aud, "https://web.push.apple.com");
});
