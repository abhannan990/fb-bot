// Three thumbnails 1280x720: node longday/thumbs.mjs FRAMES_DIR OUT_DIR
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const [D, O] = process.argv.slice(2), F = new URL('../assets/fonts/Anton-Regular.ttf', import.meta.url).href; fs.mkdirSync(O, { recursive: true }); const u = f => `file://${D}/${f}`;
const css = `@font-face{font-family:Anton;src:url(${F})}*{margin:0;box-sizing:border-box}body{width:1280px;height:720px;overflow:hidden;position:relative;background:#111;font-family:Anton;color:#fff}.a{position:absolute}.t{position:absolute;line-height:.95;white-space:nowrap;-webkit-text-stroke:14px #0b0b0b;paint-order:stroke fill;filter:drop-shadow(0 10px 14px rgba(0,0,0,.6))}.v{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 50%,rgba(0,0,0,.6))}`;
const P = {
  A: `<div class=a style="inset:0;clip-path:polygon(0 0,55% 0,45% 100%,0 100%);background:url(${u('hair.png')}) 0 0/1500px;background-position:-262px -100px;filter:contrast(1.1) saturate(1.15) brightness(1.12)"></div>
   <div class=a style="inset:0;clip-path:polygon(55% 0,100% 0,100% 100%,45% 100%);background:url(${u('bald.png')}) 0 0/1500px;background-position:60px -112px;filter:contrast(1.15) saturate(.75) brightness(1.1)"></div>
   <svg class=a width=1280 height=720><path d="M704 -10 L576 730" stroke="#fff" stroke-width=14 /></svg><div class=v></div>
   <div class=t style="left:0;width:1280px;text-align:center;bottom:14px;font-size:178px;color:#ffd21a">SAME MAN?</div>`,
  B: `<div class=a style="inset:0;background:url(${u('smoke.png')}) center/1545px;background-position:-133px -149px;filter:contrast(1.2) saturate(1.2) brightness(1.08)"></div><div class=v></div>
   <div class=a style="inset:0;background:linear-gradient(90deg,rgba(0,0,0,.55),transparent 55%)"></div>
   <div class=t style="left:44px;top:24px;font-size:230px">TAKE IT</div><div class=t style="left:44px;bottom:20px;font-size:300px;color:#ff3b1f">OFF</div>`,
  C: `<div class=a style="inset:0;background:url(${u('drill.png')}) -60px -40px/1980px;filter:contrast(1.32) saturate(1.1) brightness(1.02)"></div><div class=a style="inset:0;background:linear-gradient(90deg,rgba(120,8,4,.94) 30%,rgba(120,8,4,.55) 52%,transparent 68%)"></div>
   <div class=t style="left:50px;top:14px;font-size:360px;-webkit-text-stroke:0">DAY</div><div class=t style="left:50px;top:352px;font-size:360px;color:#ffd21a;-webkit-text-stroke:0">ZERO</div>` };
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
for (const k in P) { const f = `${O}/_${k}.html`; fs.writeFileSync(f, `<style>${css}</style>${P[k]}`); await p.goto('file://' + f); await p.waitForTimeout(500); await p.screenshot({ path: `${O}/thumbnail-${k}.jpg`, type: 'jpeg', quality: 93 }); fs.unlinkSync(f); }
await b.close();
