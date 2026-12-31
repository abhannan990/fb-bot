// Graphics for the daily long videos: pure functions of time. render(T, layer) draws every item of SPEC that is on screen. T = video seconds.
const W=1920,H=1080,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,u)=>a+(b-a)*u,sm=u=>(u=cl(u),u*u*(3-2*u)),
 out=u=>1-Math.pow(1-cl(u),4),back=u=>{u=cl(u);const c=1.9;return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2)},inq=u=>Math.pow(cl(u),3),
 rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)},
 env=(t,d,i=.22,o=.18)=>Math.min(out(t/i),1-inq((t-(d-o))/o));
const svg=(s,x='')=>`<svg class=a style="inset:0;${x}" width=1920 height=1080 viewBox="0 0 1920 1080">${s}</svg>`;
const words=(s)=>s.split(' ');
const C={
 // giant word standing behind the people (layer b)
 behind(t,d,p){const u=out(t/.35),z=1+.05*t/d,o=1-inq((t-d+.16)/.16);return `<div class="a an c" style="top:${p.y??110}px;font-size:${p.s??420}px;color:${p.col??'#fff'};opacity:${o*cl(t/.06)};transform:translateY(${(1-u)*150}px) scale(${z*mix(1.25,1,u)});letter-spacing:${p.ls??6}px;text-shadow:0 14px 60px rgba(0,0,0,.45)">${p.w}</div>`},
 // words that slam in on the voice; hits = times
 slam(t,d,p,T){const ws=p.w.split('|');let h='';const o=1-inq((t-d+.15)/.15);
  ws.forEach((w,i)=>{const k=(p.hits?T-p.hits[i]:t-i*.18);if(k<0)return;const u=out(k/.16);const last=i==ws.length-1&&p.hot!==0;h+=`<span style="display:inline-block;margin:0 ${p.gap??18}px;transform:scale(${mix(2.1,1,u)}) rotate(${mix((i%2?5:-5),0,u)}deg);opacity:${cl(k/.07)};color:${last?'var(--y)':'#fff'}">${w}</span>${p.stack?'<br>':''}`});
  return `<div class="a an c sh" style="top:${p.y??640}px;font-size:${p.s??190}px;opacity:${o};line-height:1.12">${h}</div>`},
 // lower line of plain text with a yellow bar
 low(t,d,p){const u=env(t,d,.3,.2);return `<div class=a style="left:${p.x??110}px;bottom:${p.b??120}px;opacity:${u}"><div class="an sh" style="font-size:${p.s??92}px;clip-path:inset(-20px ${(1-out(t/.35))*100}% -20px 0)">${p.w}</div>${p.sub?`<div class=sh style="font-weight:700;font-size:38px;margin-top:6px;opacity:${cl((t-.25)/.2)}">${p.sub}</div>`:''}<div style="height:9px;width:${out((t-.08)/.4)*(p.bar??340)}px;background:var(--y);margin-top:16px"></div></div>`},
 // week counter: rolling drum number, top left. from,to weeks
 week(t,d,p){const u=env(t,d,.25,.2),r=sm((t-(p.wait??.15))/(p.roll??.5)),v=mix(p.from,p.to,r),f=Math.floor(v+1e-6),fr=v-f;
  const cell=n=>`<div class=an style="height:150px;line-height:150px;font-size:132px;text-align:center;color:var(--k)">${n}</div>`;
  return `<div class=a style="left:${p.x??90}px;top:${p.y??80}px;display:flex;align-items:stretch;transform:translateX(${(1-u)*-420}px) rotate(${(1-u)*-6}deg);filter:drop-shadow(0 14px 24px rgba(0,0,0,.45))"><div class=an style="background:var(--k);color:#fff;font-size:74px;line-height:150px;padding:0 30px">${p.lab??'WEEK'}</div><div style="background:var(--y);width:${p.w??150}px;height:150px;overflow:hidden;position:relative"><div style="transform:translateY(${-fr*150}px)">${cell(f)}${cell(f+1)}</div><div class=a style="inset:0;background:linear-gradient(rgba(0,0,0,.28),transparent 28% 72%,rgba(0,0,0,.28))"></div></div></div>`},
 // hand-drawn style ring + short label pointing at a spot (x,y in px)
 point(t,d,p,T){if(p.path){const q=p.path;let i=0;while(i<q.length-2&&t>q[i+1][0])i++;const v=cl((t-q[i][0])/(q[i+1][0]-q[i][0]));p={...p,x:mix(q[i][1],q[i+1][1],v),y:mix(q[i][2],q[i+1][2],v)}}const u=out(t/.35),o=1-inq((t-d+.15)/.15),R=p.r??120,L=2*Math.PI*R,bx=p.lx??p.x+R+150,by=p.ly??p.y-R-60,ang=Math.atan2(by-p.y,bx-p.x),sx=p.x+Math.cos(ang)*R*Math.max(1,p.ry??1),sy=p.y+Math.sin(ang)*R,k=out((t-.15)/.25);
  return `<div class=a style="inset:0;opacity:${o}">${svg(`<g fill=none stroke-linecap=round stroke="#ffc21a" stroke-width=11 style="filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))"><ellipse cx=${p.x} cy=${p.y} rx=${R} ry=${R*(p.ry??.92)} pathLength="100" stroke-dasharray="${100*u} 200" transform="rotate(-80 ${p.x} ${p.y})"/><path d="M${sx} ${sy}L${mix(sx,bx,k)} ${mix(sy,by,k)}"/></g>`)}<div class="a an sh" style="left:${bx}px;top:${by}px;font-size:${p.s??96}px;transform:translate(${bx<p.x?'-100%':'0'},-60%) scale(${back((t-.25)/.25)});transform-origin:${bx<p.x?'100%':'0'} 50%;opacity:${cl((t-.25)/.08)};padding:0 18px">${p.w}</div></div>`},
 // drifting gas over the picture
 gas(t,d,p){const o=env(t,d,p.in??.8,.25)*(p.o??.8);let h='';for(let i=0;i<16;i++){const x=((rnd(i)*2400+t*(40+60*rnd(i+9))*(i%2?1:-1))%2700+2700)%2700-400,y=rnd(i+40)*900+60*Math.sin(t*.7+i),s=420+500*rnd(i+70);h+=`<div class=a style="left:${x-s/2}px;top:${y-s/2+100}px;width:${s*1.5}px;height:${s}px;background:radial-gradient(closest-side,rgba(226,232,214,${.34*(.5+.5*rnd(i+3))}),rgba(226,232,214,0));"></div>`}return `<div class=a style="inset:0;opacity:${o}">${h}</div>`},
 // rewind look: tape lines + REW + clock running back
 rewind(t,d,p){const v=Math.round(mix(p.from,p.to,sm(t/(d-.15))));let h='';for(let i=0;i<7;i++){const y=((rnd(i)*1080-t*900*(1+rnd(i+5)))%1200+1200)%1200-60;h+=`<div class=a style="left:0;right:0;top:${y}px;height:${8+34*rnd(i+20)}px;background:rgba(255,255,255,${.1+.2*rnd(i+Math.floor(t*30))})"></div>`}
  return h+`<div class="a an sh" style="right:110px;top:80px;font-size:96px;opacity:${Math.floor(t*6)%3?1:.35}">&#9664;&#9664;</div><div class="a an c sh" style="top:380px;font-size:270px"><span style="color:var(--y)">${v}</span> ${p.unit}</div>`},
 // the name you must earn: letters as empty outlines, padlock-style bar, fill when p.fill
 earn(t,d,p,T){const L=[...p.w],o=1-inq((t-d+.18)/.18);let h='';L.forEach((c,i)=>{const u=back((t-i*.045)/.3),f=p.hit?cl((T-p.hit-i*.05)/.12):0;h+=`<span style="display:inline-block;width:${p.cw??210}px;transform:translateY(${(1-u)*240}px);opacity:${cl((t-i*.045)/.08)};-webkit-text-stroke:5px ${f?'#ffc21a':'rgba(255,255,255,.95)'};color:${f?`rgba(255,194,26,${f})`:'rgba(255,255,255,.06)'}">${c}</span>`});
  const s=p.strike?out((T-p.strike)/.28):0;return `<div class="a an c" style="top:${p.y??330}px;font-size:${p.s??330}px;opacity:${o};filter:drop-shadow(0 12px 30px rgba(0,0,0,.6))">${h}<div class=a style="left:${960-840}px;top:50%;height:26px;width:${1680*s}px;background:var(--r);transform:rotate(-3deg)"></div></div>`},
 // a crowd of n people icons standing in perspective; mark = how many turn yellow
 crowd(t,d,p,T){const n=p.n??100,cols=p.cols??20,o=1-inq((t-d+.18)/.18);let h='';const rowsN=Math.ceil(n/cols);for(let i=0;i<n;i++){const r=Math.floor(i/cols),c=i%cols,dep=(r+1)/rowsN,sc=mix(.62,1.12,dep),x=960+(c-(cols-1)/2)*mix(62,92,dep),y=mix(p.y0??470,p.y1??960,Math.pow(dep,1.15)),u=back((t-r*.05-c*.012-rnd(i)*.08)/.28);if(u<=0)continue;
   const m=p.hit&&T>p.hit+rnd(i+7)*.35&&(p.mark==null||(p.mark>n/2?i%Math.round(n/(n-p.mark))!=3:i%Math.round(n/p.mark)==0));h+=`<g transform="translate(${x} ${y}) scale(${sc} ${sc*u})" fill="${m?'#ffc21a':p.col??'#e9e5d6'}"><ellipse cx=0 cy=4 rx=30 ry=8 fill="rgba(0,0,0,.35)"/><circle cx=0 cy=-104 r=17 /><path d="M-24 -82Q0 -92 24 -82L20 -34L12 -34L10 2L-10 2L-12 -34L-20 -34Z"/></g>`}
  return `<div class=a style="inset:0;opacity:${o}">${svg(h)}</div>`},
 // the road from an ordinary person to a soldier: stations on a tilted plane, a dot runs along. at = list of station names, pos from,to
 road(t,d,p){const S=p.st,n=S.length,o=1-inq((t-d+.2)/.2),pos=mix(p.from,p.to,sm((t-(p.wait??.5))/(p.run??(d-1)))),cam=pos;let h='';
  const P=i=>{const z=(i-cam)*1.0,x=960+Math.sin(i*1.15)*430/(1+Math.max(-.6,z)*.42),k=1.3/(1+Math.max(-.72,z)*.42);return[960+(x-960)*1,1000-(1-k/1.3)*1230*(z>=0?1:.7),k,z]};
  let path='',done='';for(let i=cam-.6;i<=n-1+.001;i+=.05){const q=P(i);path+=`${path?'L':'M'}${q[0]} ${q[1]}`}
  h+=`<path d="${path}" fill=none stroke="rgba(255,255,255,.7)" stroke-width=18 stroke-linecap=round stroke-dasharray="4 34"/>`;
  for(let i=n-1;i>=0;i--){const q=P(i);if(q[3]<-.75)continue;const u=back((t-.08*i)/.3),k=q[2]*u;if(k<=0)continue;const hit=pos>=i-.05;h+=`<g transform="translate(${q[0]} ${q[1]}) scale(${k})" opacity="${cl(1.5+q[3]*2)}"><ellipse rx=92 ry=34 fill="${hit?'#ffc21a':'#2a2f20'}" stroke="#fff" stroke-width=7 /><g transform="translate(0 -96)"><rect x=${-S[i].length*25-28} y=-66 width=${S[i].length*50+56} height=104 rx=10 fill="${i==n-1?'#ffc21a':'#14170f'}"/><text x=0 y=14 text-anchor=middle font-family=Anton font-size=80 fill="${i==n-1?'#14170f':'#fff'}">${S[i]}</text></g></g>`}
  return `<div class=a style="inset:0;opacity:${o*cl(t/.12)}">${p.bg===0?'':`<div class=a style="inset:0;background:radial-gradient(1400px 900px at 50% 85%,#7c8c58,#46532f 55%,#2a331e)"></div>`}${svg(h)}</div>`},
 // solid card behind graphics
 bg(t,d,p){return `<div class=a style="inset:0;opacity:${cl(t/.1)};background:${p.css??'radial-gradient(1300px 800px at 50% 40%,#59663f,#2a3220 62%,#171b11)'}"></div>`},
};
let SPEC=null;async function load(u){SPEC=await(await fetch(u)).json();await document.fonts.ready;for(const f of['80px Anton','900 40px Inter','700 40px Inter','500 40px Inter'])await document.fonts.load(f)}
function draw(T,layer){let h='',n=0;for(const g of SPEC.gfx){if(T<g.t0-1e-4||T>=g.t1-1e-4)continue;if((g.p.layer??(g.c=='behind'?'b':'f'))!=layer)continue;h+=C[g.c](T-g.t0,g.t1-g.t0,g.p,T);n++}document.getElementById('r').innerHTML=h.replace(/(=[^\s"'<>]+)\/>/g,'$1 />');return n}
