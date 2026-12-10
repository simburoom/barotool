// 설치 가능한 앱(PWA)용 최소 서비스 워커: 화면 파일만 잠깐 보관하고 데이터는 항상 새로 받는다.
const C = "now-v2";
self.addEventListener("install", e => { self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/") || u.pathname.endsWith(".json")) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(C).then(x => x.put(e.request, c)); return r; }).catch(() => caches.match(e.request)));
});

// 알림: 서버는 내용 없는 신호만 보내고, 문구는 여기서 받아 온다.
self.addEventListener("push", e => {
  e.waitUntil((async () => {
    let m = { title: "지금 현장 알림", body: "신청한 장소 상황이 바뀌었어요.", url: "/now/" };
    try {
      const sub = await self.registration.pushManager.getSubscription();
      const c = await (await fetch("/now/api.json")).json();
      const r = await fetch(c.url.replace(/\/$/, "") + "/api/push/msg?e=" + encodeURIComponent(sub.endpoint));
      if (r.ok) m = await r.json();
    } catch (err) {}
    await self.registration.showNotification(m.title, { body: m.body, icon: "/now/icon-192.png", data: { url: m.url } });
  })());
});
self.addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil(clients.openWindow((e.notification.data && e.notification.data.url) || "/now/")); });
