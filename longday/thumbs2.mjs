// MrBeast-style thumbnails: one big face, flat bright colours, thick outlines, at most two words. node longday/thumbs2.mjs FRAMES_DIR OUT_DIR
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const [D, O] = process.argv.slice(2), F = new URL('../assets/fonts/Anton-Regular.ttf', import.meta.url).href; fs.mkdirSync(O, { recursive: true }); const u = f => `file://${D}/${f}`;
const out = (w, c = '#fff', g = 'rgba(0,0,0,.55)') => `filter:${[[w, 0], [-w, 0], [0, w], [0, -w]].map(p => `drop-shadow(${p[0]}px ${p[1]}px 0 ${c})`).join(' ')} drop-shadow(0 0 30px ${g})`;
const rays = (c, a = .16) => `<div class=a style="inset:-300px;background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(255,255,255,${a}) 0 7deg,transparent 7deg 14deg)"></div>`;
const css = `@font-face{font-family:Anton;src:url(${F})}*{margin:0;box-sizing:border-box}body{width:1280px;height:720px;overflow:hidden;position:relative;font-family:Anton;color:#fff}.a{position:absolute}.t{position:absolute;line-height:1;white-space:nowrap;-webkit-text-stroke:26px #000;paint-order:stroke fill;filter:drop-shadow(0 9px 0 rgba(0,0,0,.55))}`;
const arrow = (x, y, r, s = 1) => `<svg class=a style="left:${x}px;top:${y}px;overflow:visible;filter:drop-shadow(0 8px 0 rgba(0,0,0,.45))" width=1 height=1><g transform="rotate(${r}) scale(${s})"><path d="M-130 -34H20V-88L140 0L20 88V34H-130Z" fill="#ff1f1f" stroke="#fff" stroke-width=16 stroke-linejoin="round"/></g></svg>`;
const P = {
  A: `<div class=a style="inset:0;background:radial-gradient(circle at 75% 40%,#c8ff5a,#2fd60f 60%)"></div>
   <div class=a style="left:0;top:0;width:800px;height:720px;background:url(${u('g77.1.png')}) -880px -30px/1660px;filter:contrast(1.4) saturate(1.5) brightness(1.3);-webkit-mask-image:linear-gradient(90deg,#000 78%,transparent)"></div>
   <div class=a style="left:0;top:0;width:800px;height:720px;background:#39ff14;mix-blend-mode:multiply;opacity:.62;-webkit-mask-image:linear-gradient(90deg,#000 78%,transparent)"></div>
   <div class=a style="inset:0;background:radial-gradient(ellipse 520px 260px at 250px 700px,rgba(200,255,90,.95),transparent 72%),radial-gradient(ellipse 380px 260px at 690px 330px,rgba(205,255,110,.7),transparent 70%),radial-gradient(ellipse 420px 130px at 200px 20px,rgba(205,255,110,.75),transparent 70%)"></div>
   <img class=a src="${u('A_man.png')}" style="width:1560px;left:-278px;top:-146px;${out(6)}">
   <div class=t style="left:30px;bottom:20px;font-size:200px;color:#ffe600">NO MASK</div>`,
  B: `<div class=a style="left:0;top:0;width:640px;height:720px;overflow:hidden;background:radial-gradient(circle at 50% 45%,#5fe0ff,#0a8bff)">${rays()}<img class=a src="${u('B1.png')}" style="width:1390px;left:-355px;top:-58px;${out(5)}"></div>
   <div class=a style="left:640px;top:0;width:640px;height:720px;overflow:hidden;background:radial-gradient(circle at 50% 45%,#ffd23c,#ff5a00)">${rays()}<img class=a src="${u('B2.png')}" style="width:1500px;left:-552px;top:-118px;${out(5)}"></div>
   <div class=a style="left:632px;top:0;width:16px;height:720px;background:#fff"></div>${arrow(640, 560, 0, 1.15)}`,
  C: `<div class=a style="inset:0;background:url(${u('h20.3.png')}) -110px 0/1480px;filter:contrast(1.3) saturate(1.7) brightness(1.12)"></div>
   <div class=a style="left:0;top:0;width:1280px;height:330px;background:linear-gradient(180deg,#0096ff 0,#2fb4ff 60%,rgba(70,190,255,0));"></div>
   <img class=a src="${u('C_man.png')}" style="width:1960px;left:-120px;top:-30px;${out(6)}">
   <div class=t style="right:36px;top:24px;font-size:250px;color:#ffe600">10</div><div class=t style="right:36px;top:262px;font-size:130px">WEEKS</div>` };
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
for (const k in P) { const f = `${O}/_${k}.html`; fs.writeFileSync(f, `<style>${css}</style>${P[k]}`); await p.goto('file://' + f); await p.waitForTimeout(500); await p.screenshot({ path: `${O}/thumbnail-${k}.jpg`, type: 'jpeg', quality: 93 }); fs.unlinkSync(f); }
await b.close();
