/* The site has moved. This lets go of the copy kept for the old address. */
addEventListener('install',()=>skipWaiting());
addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of['aryavart','aryavart-page'])await caches.delete(k);await registration.unregister()})()));
