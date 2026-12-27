export const SW = `
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("push", e => {
  let m = { text: "확인할 일이 있어요" };
  try { m = e.data.json(); } catch (x) {}
  e.waitUntil((async () => {
    await self.registration.showNotification("급한 알림", { body: m.text, tag: (m.id || "x") + "-" + (m.n || 1), data: { url: m.url } });
    // 세 번 울린 뒤에는 같은 알림을 하나만 남긴다
    if (m.n && m.n === m.of) for (const o of await self.registration.getNotifications()) if (o.tag.startsWith(m.id + "-") && o.tag !== m.id + "-" + m.n) o.close();
  })());
});
self.addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil(self.clients.openWindow("./")); });
`;
export const page = pub => `<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">
<title>급한 알림</title><link rel="manifest" href="manifest.json"><link rel="apple-touch-icon" href="icon.png"><link rel="icon" href="icon.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="급한 알림"><meta name="theme-color" content="#f6f4ef" media="(prefers-color-scheme:light)"><meta name="theme-color" content="#17181a" media="(prefers-color-scheme:dark)">
<style>
:root{--bg:#f6f4ef;--fg:#1d1e20;--sub:#64666b;--line:#dcd8ce;--hot:#c8371f;--on:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#f1f0ec;--sub:#a3a5aa;--line:#33353a;--hot:#ff6a4d;--on:#1d0a05}}
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.55 -apple-system,"Apple SD Gothic Neo",sans-serif;word-break:keep-all;padding:calc(28px + env(safe-area-inset-top)) 22px calc(28px + env(safe-area-inset-bottom))}
main{max-width:440px;margin:auto}h1{font-size:28px;line-height:1.3;margin:0 0 8px;letter-spacing:-.02em}p{margin:0 0 16px;color:var(--sub)}
ol{margin:20px 0;padding-left:1.4em}li{margin:0 0 12px}li b{font-weight:700}
button,a.go{display:block;width:100%;min-height:54px;border-radius:14px;border:0;font-family:inherit;font-size:18px;font-weight:600;line-height:54px;padding:0;text-align:center;text-decoration:none;margin:0 0 12px;background:var(--hot);color:var(--on)}
button.two{background:none;color:var(--fg);border:1px solid var(--line)}button:disabled{opacity:.5}
#msg{min-height:1.6em;color:var(--fg)}h2{font-size:16px;margin:28px 0 4px}ul{list-style:none;margin:0;padding:0}ul li{border-top:1px solid var(--line);padding:12px 0;margin:0}time{display:block;color:var(--sub);font-size:14px}
</style></head><body><main>
<section id="install" hidden><h1>홈 화면에 추가해 주세요</h1><p>아이폰은 홈 화면에 추가해야 알림이 와요.</p>
<ol><li>사파리에서 <b>공유</b> 버튼을 누르세요. 안 보이면 <b>⋯</b> 안에 있어요.</li><li><b>홈 화면에 추가</b>를 누르고 <b>추가</b>를 누르세요.</li><li>홈 화면의 <b>급한 알림</b>을 여세요.</li></ol></section>
<section id="other" hidden><h1>아이폰에서 열어 주세요</h1><p>이 앱은 아이폰 홈 화면에서만 알림을 받아요.</p></section>
<section id="off" hidden><h1>급한 알림을 켤까요?</h1><p>급한 일만 세 번 연달아 울려요.</p><button id="on">알림 켜기</button></section>
<section id="ready" hidden><h1>알림이 켜져 있어요</h1><p>급한 일은 세 번 연달아 울려요. 폰을 잠그고 있으면 워치로 가요.</p>
<button class="two" id="try">10초 뒤 시험 알림 받기</button></section>
<p id="msg" role="status"></p>
<section id="hist" hidden><a class="go" id="go" hidden>채팅 열기</a><h2>최근 알림</h2><ul id="list"></ul></section>
</main><script>
const $=i=>document.getElementById(i),PUB="${pub}",say=t=>$("msg").textContent=t;
const show=i=>["install","other","off","ready"].forEach(x=>$(x).hidden=x!==i);
const ios=/iPhone|iPad|iPod/.test(navigator.userAgent),app=matchMedia("(display-mode: standalone)").matches||navigator.standalone===true;
const post=(p,b)=>fetch(p,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify(b||{})}).then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
const key=Uint8Array.from(atob(PUB.replace(/-/g,"+").replace(/_/g,"/")),c=>c.charCodeAt(0));
let reg;
async function save(){let s=await reg.pushManager.getSubscription();if(!s)s=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:key});await post("sub",s.toJSON())}
async function hist(){try{const d=await(await fetch("recent",{cache:"no-store"})).json();$("hist").hidden=!d.length;$("list").replaceChildren(...d.map(x=>{const l=document.createElement("li"),t=document.createElement("time");t.textContent=new Date(x.at).toLocaleString("ko-KR",{month:"long",day:"numeric",hour:"numeric",minute:"2-digit"});l.append(x.text,t);return l}));const u=d.find(x=>x.url);$("go").hidden=!u;if(u)$("go").href=u.url}catch(e){}}
$("on").onclick=async()=>{$("on").disabled=true;say("켜는 중이에요");try{const p=await Notification.requestPermission();if(p!=="granted"){say("알림이 꺼져 있어요. 아이폰 설정 > 알림 > 급한 알림에서 켜 주세요.");return}await save();show("ready");say("켜졌어요. 위 버튼으로 워치 울림을 확인해 보세요.")}catch(e){say("켜지 못했어요. 앱을 닫았다가 다시 열어 눌러 주세요.")}finally{$("on").disabled=false}};
$("try").onclick=async()=>{$("try").disabled=true;try{await post("test");say("지금 폰을 잠가 주세요. 10초 뒤에 울려요.")}catch(e){say("보내지 못했어요. 잠시 뒤 다시 눌러 주세요.")}setTimeout(()=>$("try").disabled=false,20000)};
(async()=>{if(!ios)return show("other");if(!app)return show("install");
if(!("serviceWorker"in navigator)||!("PushManager"in window)){show("off");$("on").disabled=true;return say("아이폰을 iOS 16.4 이상으로 올려야 알림을 받을 수 있어요.")}
await navigator.serviceWorker.register("sw.js");reg=await navigator.serviceWorker.ready;
if(Notification.permission==="granted"){try{await save();show("ready")}catch(e){show("off")}}else show("off");hist()})();
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&reg)hist()});
</script></body></html>`;
