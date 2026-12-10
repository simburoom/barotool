// 메타 앱 심사용 시연 영상 녹화: 시험용 주소에서 검색 → 스레드 글 표시 → 원문 이동
import { chromium } from "playwright";
const BASE = process.env.BASE, Q = process.env.Q || "강남역";
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, recordVideo: { dir: "out", size: { width: 1280, height: 720 } }, locale: "ko-KR" });
const p = await ctx.newPage();
await p.route(/googlesyndication|doubleclick/, r => r.abort());
await p.goto(BASE + "/now/"); await p.waitForTimeout(2000);
await p.click("#q"); await p.keyboard.type(Q, { delay: 180 }); await p.waitForTimeout(800);
await p.keyboard.press("Enter");
await p.waitForSelector("#ai", { timeout: 60000 }); await p.waitForFunction(() => !document.body.innerText.includes("더 찾는 중") && !document.body.innerText.includes("알아보는 중"), null, { timeout: 90000 }); await p.waitForTimeout(3000);
const th = p.locator("a.post", { hasText: "스레드" }).first();
const n = await th.count(); console.log("threads items:", n);
if (n) {
  await th.scrollIntoViewIfNeeded(); await p.waitForTimeout(1500);
  await th.evaluate(e => { e.style.outline = "3px solid #e11"; e.removeAttribute("target"); }); await p.waitForTimeout(3500);
  await th.click(); await p.waitForTimeout(7000);
} else { await p.mouse.wheel(0, 600); await p.waitForTimeout(3000); }
await p.screenshot({ path: "out/last.png" });
await ctx.close(); await b.close();
