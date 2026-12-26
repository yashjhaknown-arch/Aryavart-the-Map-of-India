/* Keeps the page itself on the reader's device, so that the next visit starts at once, also without a connection. (The data is kept by the page, see the head of index.html.)
   The page is always asked for anew; the kept copy is shown only when no answer comes. Its parts carry a version, the start of their SHA-256, and only a part that fits its version is kept. */
const BOX='aryavart-page',HOME=new URL('./',self.location).href,box=()=>caches.open(BOX),
 mine=u=>u.href.startsWith(HOME)&&/^(?:(?:lib|fonts)\/)?[\w.-]+\.(?:js|css|svg|png|woff2)(?:\?v=\w+)?$/.test(u.href.slice(HOME.length).split('#')[0])&&!u.pathname.endsWith('/sw.js'),
 fits=async(u,b)=>{const v=new URL(u).searchParams.get('v');return!v||[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('').startsWith(v)},
 /* fetch a part and keep it. If the file no longer fits the version asked for, a kept copy goes too */
 load=async(u,o)=>{const r=await fetch(u,o);if(r.ok&&r.status==200){const b=await r.clone().arrayBuffer(),c=await box();if(await fits(u,b))await c.put(u,new Response(b,{headers:{'content-type':r.headers.get('content-type')||''}}));else await c.delete(u)}return r},
 /* the parts a page names are fetched ahead; those of older versions go */
 parts=async h=>{const c=await box(),N=[...h.matchAll(/(?:src|href)="((?:(?:lib|fonts)\/)?[\w.-]+\.(?:js|css|svg|woff2)(?:\?v=\w+)?)"/g)].map(m=>new URL(m[1],HOME).href),v=h.match(/"mesh\.js":\["(\w+)"/);if(v)N.push(HOME+'mesh.js?v='+v[1]);
  const get=u=>c.match(u).then(k=>k||load(u)),css=N.find(u=>/style\.css/.test(u));if(css)for(const m of(await(await get(css)).text()).matchAll(/url\((fonts\/[\w.-]+)\)/g))N.push(HOME+m[1]);
  await Promise.all([...new Set(N)].map(get));for(const r of await c.keys())if(r.url!=HOME&&!N.includes(r.url)&&/\?v=/.test(r.url))await c.delete(r)},
 page=async h=>{await parts(h);await(await box()).put(HOME,new Response(h,{headers:{'content-type':'text/html; charset=utf-8'}}))};
addEventListener('install',e=>{self.skipWaiting();e.waitUntil(fetch(HOME,{cache:'no-cache'}).then(r=>r.ok&&r.text().then(page)).catch(()=>{}))});
addEventListener('activate',e=>e.waitUntil(clients.claim()));
addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!='GET'||u.origin!=location.origin)return;
 if(q.mode=='navigate'){const p=u.origin+u.pathname;if(p!=HOME&&p!=HOME+'index.html')return;
  const net=fetch(q),old=()=>box().then(c=>c.match(HOME)).catch(()=>{});e.waitUntil(net.then(r=>r.ok&&r.clone().text().then(page)).catch(()=>{}));
  e.respondWith(Promise.race([net.then(r=>r.status<500?r:old()).catch(old),new Promise(r=>setTimeout(r,3500)).then(old)]).then(r=>r||net));return}
 if(!mine(u))return;
 e.respondWith((async()=>{const k=await(await box()).match(q.url);if(!k)return load(q.url);if(!/woff2$/.test(q.url))e.waitUntil(new Promise(r=>setTimeout(r,9000)).then(()=>load(q.url,{cache:'no-cache'})).catch(()=>{}));return k})().catch(()=>fetch(q)))});
