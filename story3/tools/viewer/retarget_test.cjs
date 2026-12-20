const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage(); p.on('console',m=>{if(!/GPU stall|THREE/.test(m.text()))console.warn(m.text())}); p.on('pageerror',e=>console.warn('ERR',e.message));
 await p.goto('http://127.0.0.1:8765/story3/tools/viewer/retarget_test.html'); await p.waitForFunction('window.ready');
 const [model,clip]=process.argv.slice(2); const r=await p.evaluate(([m,c])=>window.go(m,c,[0.3,1.0,1.8,2.6]),[model,clip]);
 r.out.forEach((d,i)=>fs.writeFileSync(`/tmp/mv/rt-${model}-${i}.jpg`,Buffer.from(d.split(',')[1],'base64'))); console.log(model,clip,r.bones); await b.close(); })();
