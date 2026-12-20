const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage(); p.on('console',m=>console.warn(m.text()));
 await p.goto('http://127.0.0.1:8765/story3/tools/viewer/model_sheet.html'); await p.waitForFunction('window.ready');
 for (const n of process.argv.slice(2)) { try { const r=await p.evaluate(u=>window.shoot(u),'/story3/assets/sketchfab/'+n+'.glb');
   r.out.forEach((d,i)=>fs.writeFileSync(`/tmp/mv/${n}-${i}.jpg`,Buffer.from(d.split(',')[1],'base64'))); delete r.out; console.log(n,JSON.stringify(r)); } catch(e){console.log(n,'ERR',e.message)} }
 await b.close(); })();
