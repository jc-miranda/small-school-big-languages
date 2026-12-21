// Small School, Big English — service worker simples (rede primeiro, cache de reserva)
const CACHE = "small-school-v58";
self.addEventListener("install", e => { self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>clients.claim())); });
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const u=new URL(e.request.url);
  if(u.origin!==self.location.origin||e.request.headers.has("Authorization"))return;
  e.respondWith(
    fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy));
      return r;
    }).catch(() => caches.match(e.request))
  );
});
self.addEventListener("push", e => {
  let d = {title:"Small School, Big English", body:"Você tem um aviso novo na escola."};
  try { d = {...d, ...e.data.json()}; } catch(_){}
  e.waitUntil(self.registration.showNotification(d.title, {
    body:d.body, icon:"/icon-192.png", badge:"/icon-192.png",
    data:{url:d.url || "/"}
  }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({type:"window"}).then(cs => {
    for (const c of cs) { if ("focus" in c) return c.focus(); }
    return clients.openWindow(e.notification.data.url || "/");
  }));
});
