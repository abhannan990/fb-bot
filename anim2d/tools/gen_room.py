# Simple Indian village room interior (flat vector, Animated-Stories-like): back wall + corner, dark lower band, floor, jute mat, clay pot, window.
import sys, cairosvg
OUT = sys.argv[1]
L = '#3b2219'
def p(d, f, w=0): return f'<path d="{d}" fill="{f}"' + (f' stroke="{L}" stroke-width="{w}" stroke-linejoin="round"/>' if w else '/>')
b = ''
b += p('M 0 0 H 1120 V 760 H 0 Z', '#8e5c4a')                       # back wall
b += p('M 0 520 H 1120 V 760 H 0 Z', '#7b3b3c')                     # lower band
b += p('M 0 512 H 1120 V 524 H 0 Z', '#6a3133')
b += p('M 1120 0 L 1230 0 L 1230 860 L 1120 760 Z', '#7a4c3d')        # corner pillar side
b += p('M 1230 0 H 1920 V 860 H 1230 Z', '#97644f')                   # right wall
b += p('M 1230 590 H 1920 V 860 H 1230 Z', '#843f40')
b += p('M 1230 582 H 1920 V 594 H 1230 Z', '#6a3133')
# bricks hint
for (x, y) in [(120, 140), (180, 168), (760, 90), (820, 118), (1400, 200), (1460, 228), (980, 300)]:
    b += p(f'M {x} {y} h 70 v 22 h -70 Z', '#86533f')
# window on right wall with trees
b += p('M 1640 120 H 1880 V 470 H 1640 Z', '#4a3026', 4)
b += p('M 1656 136 H 1864 V 454 H 1656 Z', '#2f6b3a')
b += p('M 1656 300 C 1700 240 1760 250 1800 300 C 1830 260 1864 270 1864 300 V 454 H 1656 Z', '#3f8a46')
b += p('M 1656 136 H 1864 V 200 C 1800 230 1720 220 1656 190 Z', '#58a8c8')
b += p('M 1754 136 H 1766 V 454 H 1754 Z', '#4a3026', 3)
b += p('M 1630 462 H 1890 V 486 H 1630 Z', '#6a4a36', 3)
# floor
b += p('M 0 760 L 1120 760 L 1230 860 L 1920 860 V 1080 H 0 Z', '#7a5440')
b += p('M 0 760 L 1120 760 L 1230 860 L 1920 860 V 880 H 1220 L 1110 780 H 0 Z', '#6a4636')
# jute mat
b += p('M 420 860 L 1240 860 L 1420 1060 L 300 1060 Z', '#c9a24a', 3)
b += p('M 444 874 L 1228 874 L 1392 1046 L 330 1046 Z', '#5c4a3a')
for i in range(1, 9): x0 = 444 + i * 87; b += f'<path d="M {x0} 874 L {330 + i * 118} 1046" stroke="#4e3e30" stroke-width="2"/>'
# clay pot (right corner)
b += p('M 1560 900 C 1500 900 1480 960 1490 1010 C 1500 1050 1540 1070 1600 1070 C 1660 1070 1700 1050 1710 1010 C 1720 960 1700 900 1640 900 Z', '#b0643a', 3)
b += p('M 1560 900 C 1520 920 1500 960 1504 1000 C 1510 1040 1540 1060 1580 1066 C 1550 1020 1550 950 1580 905 Z', '#8e4c2c')
b += p('M 1550 880 H 1650 V 906 H 1550 Z', '#c27a4a', 3)
b += p('M 1540 872 C 1560 860 1640 860 1660 872 L 1650 884 H 1550 Z', '#e8e0d0', 3)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">{b}</svg>'
open(OUT + '.svg', 'w').write(svg); cairosvg.svg2png(bytestring=svg.encode(), write_to=OUT + '.png')
