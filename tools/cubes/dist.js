// Writes the district borders, as the page draws them, for cube.py.   node dist.js http://localhost:PORT/ districts.json
const{chromium}=require('playwright'),fs=require('fs');const[,,U,out]=process.argv;
(async()=>{const b=await chromium.launch(),p=await b.newPage();
 await p.route(/\/app\.js(\?|$)/,async r=>{const q=await r.fetch(),t=await q.text(),i=t.lastIndexOf('}');await r.fulfill({response:q,body:t.slice(0,i)+'\nwindow.__ev=s=>eval(s)}'})});
 await p.goto(U+'#ls');await p.waitForFunction(()=>window.__ev&&__ev('ready'),null,{timeout:60000});
 fs.writeFileSync(out,JSON.stringify(await p.evaluate(()=>__ev('L.lo.F.map(f=>[f.p.i,f.rings.map(g=>g.map(p=>[+p[0].toFixed(3),+p[1].toFixed(3)]))])'))));await b.close()})();
