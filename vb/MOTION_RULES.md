# Motion rules (all graphics in vb/ edits)
Goal: nothing moves like a robot. Every graphic has a JOB: one sentence on what the viewer must feel in 3 s.
1. No two elements enter with the same move or the same speed in one shot (slam / rise / drop / slide_l / slide_r / typewriter).
2. Entrances overshoot and settle (ease-out-back), 0.2-0.5 s. Hits (slam) are fastest, supporting lines slowest.
3. Stagger: the second line starts 0.25-0.75 s after the first, never together.
4. Every element leaves before the cut (fade + 20 px drift up in the last 0.2 s); nothing is chopped by a hard cut.
5. Camera never stops: 3D shots push in 3-9 %, maps ease in and ease back, freezes creep 5 %.
6. Big moments get a body reaction: shake, flash, zoom bump, sound hit on the same frame.
7. Real material only: real terrain, real borders, real unit names and times. No placeholder text.
Helper: assemble_full.mt(img, xy, txt, font, size, colour, u, kind, dur, left).
