// beats and real word times of the voice; until the voice is recorded the script lengths are used
const json = s => fetch(s).then(r => r.ok ? r.json() : null).catch(() => null);
const SH = await json('src/shots.json'); export const TL = await json('src/timeline.json');
export const B = SH.beats.map(b => b.start), DU = SH.beats.map(b => b.dur), END = B.at(-1) + DU.at(-1);
const val = q => Array.isArray(q) ? q : Object.values(q), cl = s => s.toLowerCase().replace(/[^a-z0-9-]/g, '');
// time of a spoken word, counted from the start of its beat
export const T = (i, s, f = 0.3) => { const k = TL && (TL.lines[i].words || []).find(q => cl(val(q)[0]) === s); return k ? val(k)[1] - B[i] : DU[i] * f; };
export const CAPS = []; for (const l of TL ? TL.lines : []) { const tk = l.text.split(/\s+/), tm = (l.words || []).map(q => val(q)[1]); let cur = []; const out = () => { if (cur.length) CAPS.push({ s: tm[cur[0]] ?? l.start + (l.end - l.start) * cur[0] / tk.length, le: l.end, t: cur.map(i => tk[i]).join(' ') }); cur = []; }; tk.forEach((q, i) => { cur.push(i); if (cur.length === 3 || /[.,!?]$/.test(q) || (cur.length === 2 && tk.slice(cur[0], i + 1).join(' ').length > 13)) out(); }); out(); }
CAPS.forEach((c, i) => { const n = CAPS[i + 1]; c.e = n ? Math.min(n.s, c.s + 2.2, c.le + 0.12) : c.le + 0.3; });
