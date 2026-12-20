# Vector cut-out woman puppet (Animated-Stories-style: flat fill + one shadow tone + thin dark outline), drawn in code.
# All parts share one 700x1500 coordinate frame, so at rest pivot == at == the joint position.
# usage: python3 gen_woman.py OUTDIR [palette]  -> part SVGs + char.json + preview.png
import json, os, sys

W, H = 700, 1500
OUT = sys.argv[1]
PAL = dict(skin='#eab592', skinS='#d39773', line='#3b2219', hair='#86282b', hairS='#5f1a1e', hairH='#a8403f',
           cloth='#6e6866', clothS='#55504e', trim='#7f9cb3', trimS='#67839a', pants='#7f9cb3', pantsS='#67839a',
           lip='#cf5f72', lipS='#a8475a', iris='#4a2a1a', brow='#4a1c1a', shoe='#5a3a2a')
if len(sys.argv) > 2: PAL.update(json.loads(sys.argv[2]))
P = PAL
LW = 3.2

def path(d, fill, stroke=True, w=LW, extra=''):
    s = f' stroke="{P["line"]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ''
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'

def shade(d, col):  # shadow shape, no outline
    return f'<path d="{d}" fill="{col}"/>'

def line(d, w=2.4, col=None):
    return f'<path d="{d}" fill="none" stroke="{col or P["line"]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

parts = {}

# ---------------- back hair (behind everything)
parts['hairBack'] = path('M 300 200 C 282 226 272 260 270 300 C 266 360 266 430 272 490 C 276 540 284 576 296 600 '
                         'C 320 594 340 588 360 588 C 390 588 414 592 440 598 C 452 540 456 470 452 400 C 448 320 440 250 424 196 Z', P['hair']) + \
    shade('M 300 200 C 282 226 272 260 270 300 C 266 360 266 430 272 490 C 276 540 284 576 296 600 C 304 596 310 592 314 588 C 296 500 292 340 308 230 Z', P['hairS'])

# ---------------- legs (pants) + feet
def leg(x0, x1, sgn):
    # thigh hidden by kameez; visible from 980 to ankle 1420
    d = f'M {x0} 960 C {x0-2} 1100 {x0+4} 1260 {x0+8} 1412 L {x1-6} 1412 C {x1-2} 1260 {x1} 1100 {x1+2} 960 Z'
    s = f'M {x0} 960 C {x0-2} 1100 {x0+4} 1260 {x0+8} 1412 L {x0+20} 1412 C {x0+16} 1260 {x0+12} 1100 {x0+12} 960 Z'
    shoe = f'M {x0+4} 1408 C {x0+2} 1440 {x0+6} 1462 {x0+18} 1470 L {x1+18*sgn+10} 1472 C {x1+24} 1468 {x1+22} 1452 {x1+6} 1440 C {x1-2} 1430 {x1-6} 1416 {x1-6} 1408 Z'
    return path(d, P['pants']) + shade(s, P['pantsS']) + path(f'M {x0+6} 1400 L {x1-4} 1400 L {x1-4} 1414 L {x0+6} 1414 Z', P['trimS'], w=2) + path(shoe, P['shoe'])
parts['legL'] = leg(298, 342, 1)
parts['legR'] = leg(362, 406, 1)

# ---------------- torso: kameez (long tunic) with side slits, neck
torso = ('M 268 400 C 282 388 306 382 326 378 L 386 378 C 410 382 432 390 446 402 '   # shoulders
         'C 452 440 450 470 444 500 C 436 540 420 570 420 600 '                         # right side to waist
         'C 432 650 444 700 448 760 C 452 840 456 920 460 990 '                         # hip to hem
         'C 410 1000 300 1000 250 990 C 254 920 258 840 262 760 C 266 700 280 650 294 600 '
         'C 292 570 276 540 270 500 C 264 470 262 440 268 400 Z')
torsoS = ('M 268 400 C 262 440 264 470 270 500 C 276 540 288 570 288 600 C 278 650 266 700 262 760 C 258 840 254 920 250 990 '
          'C 262 993 276 995 290 996 C 290 900 296 760 310 640 C 318 580 300 520 296 470 C 292 440 286 410 300 386 Z')
neck = 'M 336 312 C 336 336 334 356 330 380 C 344 392 372 392 388 380 C 384 356 382 336 382 310 Z'
neckS = 'M 334 318 C 334 336 334 350 332 362 C 350 368 370 360 382 340 L 382 316 Z'
vneck = 'M 330 378 L 358 432 L 388 378 C 376 370 344 370 330 378 Z'
parts['torso'] = (path(neck, P['skin']) + shade(neckS, P['skinS']) + path(torso, P['cloth']) + shade(torsoS, P['clothS'])
    + path(vneck, P['skin'], stroke=False) + line('M 324 378 L 358 440 L 394 378', 7, P['trim']) + line('M 324 378 L 358 440 L 394 378', 1.6)
    + line('M 358 440 L 358 470', 1.8)
    + line('M 262 820 L 264 990', 1.6) + line('M 452 820 L 458 990', 1.6)                     # side slits
    + path('M 250 978 C 300 988 410 988 460 978 L 461 996 C 410 1006 300 1006 249 996 Z', P['trim'], w=2)
    + line('M 300 470 C 316 500 340 506 356 494', 1.6, P['clothS']) + line('M 362 494 C 382 506 410 500 430 470', 1.6, P['clothS'])
    + line('M 300 600 C 330 608 390 608 420 600', 1.4, P['clothS']))

# ---------------- arms (upper arm with 3/4 sleeve, forearm, hand), both hang
def arm(side):
    if side == 'L':
        up = 'M 270 398 C 248 410 240 450 238 500 C 236 540 236 580 238 612 L 284 612 C 286 580 288 540 290 500 C 292 460 296 425 300 404 Z'
        upS = 'M 270 398 C 248 410 240 450 238 500 C 236 540 236 580 238 612 L 254 612 C 254 560 256 480 268 420 Z'
        cuff = 'M 236 598 L 286 598 L 287 622 L 235 622 Z'
        fore = 'M 241 616 C 238 680 238 740 244 790 L 274 790 C 280 740 284 680 282 616 Z'
        foreS = 'M 241 616 C 238 680 238 740 244 790 L 254 790 C 250 740 250 680 254 616 Z'
        hand = ('M 245 786 C 239 806 238 830 241 852 C 243 864 247 874 253 878 C 257 880 261 876 261 870 L 261 862 '
                'C 265 868 271 866 271 858 C 275 856 277 850 276 842 C 278 826 278 804 274 786 Z')
        thumb = 'M 272 802 C 284 808 289 822 285 836 C 283 840 278 838 277 832'
        fl = ['M 254 846 L 257 872', 'M 264 844 L 266 862']
        joints = dict(arm=(270, 408), fore=(260, 612), hand=(259, 788))
    else:
        up = 'M 444 398 C 466 410 474 450 476 500 C 478 540 478 580 476 612 L 430 612 C 428 580 426 540 424 500 C 422 460 418 425 414 404 Z'
        upS = 'M 444 398 C 466 410 474 450 476 500 C 478 540 478 580 476 612 L 462 612 C 462 560 460 480 450 420 Z'
        cuff = 'M 428 598 L 478 598 L 479 622 L 427 622 Z'
        fore = 'M 432 616 C 432 680 434 740 440 790 L 470 790 C 476 740 476 680 473 616 Z'
        foreS = 'M 460 616 C 464 680 464 740 460 790 L 470 790 C 476 740 476 680 473 616 Z'
        hand = ('M 469 786 C 475 806 476 830 473 852 C 471 864 467 874 461 878 C 457 880 453 876 453 870 L 453 862 '
                'C 449 868 443 866 443 858 C 439 856 437 850 438 842 C 436 826 436 804 440 786 Z')
        thumb = 'M 442 802 C 430 808 425 822 429 836 C 431 840 436 838 437 832'
        fl = ['M 460 846 L 457 872', 'M 450 844 L 448 862']
        joints = dict(arm=(444, 408), fore=(454, 612), hand=(455, 788))
    return (path(up, P['cloth']) + shade(upS, P['clothS']) + path(cuff, P['trim'], w=2.4),
            path(fore, P['skin']) + shade(foreS, P['skinS']),
            path(hand, P['skin']) + path(thumb, P['skin'], w=2.2) + line(fl[0], 1.4) + line(fl[1], 1.4), joints)
aL = arm('L'); aR = arm('R')
palm = ('M 441 786 C 436 800 434 816 438 830 C 436 846 438 866 442 880 C 444 886 450 886 450 878 L 449 852 '
        'C 452 870 454 888 458 892 C 462 896 467 892 466 884 L 463 852 C 468 868 471 882 475 884 C 479 886 482 882 480 874 L 475 846 '
        'C 480 856 484 864 488 864 C 492 864 492 858 489 850 C 484 830 478 812 474 796 L 470 786 Z')
palmTh = 'M 440 800 C 428 806 418 818 414 832 C 412 840 418 842 424 836 C 430 826 436 820 442 818'
parts_extra = {'handRopen': path(palm, P['skin']) + shade('M 446 800 C 452 812 464 816 472 808 C 466 822 452 826 444 816 Z', P['skinS']) + path(palmTh, P['skin'], w=2.2)
               + line('M 450 820 C 456 832 466 834 474 826', 1.4, P['skinS'])}
parts['armL'], parts['foreArmL'], parts['handL'] = aL[:3]
parts['armR'], parts['foreArmR'], parts['handR'] = aR[:3]

# ---------------- head (3/4 view facing screen right): face, ear, nose, front hair
face = ('M 298 200 C 290 232 288 262 294 284 C 300 300 316 314 334 322 C 346 327 358 328 366 324 '
        'C 380 316 392 302 400 288 C 406 278 408 270 408 262 C 412 258 414 252 412 244 '
        'C 414 222 412 204 404 188 C 380 162 322 162 298 200 Z')
faceS = 'M 298 200 C 290 232 288 262 294 284 C 300 300 316 314 334 322 C 322 296 314 262 318 222 Z'
ear = 'M 296 246 C 284 240 278 252 282 266 C 284 278 292 286 300 284 Z'
head = path(face, P['skin']) + shade(faceS, P['skinS']) + path(ear, P['skin'], w=2.4) + line('M 290 256 C 288 264 292 272 296 274', 1.6)
head += line('M 380 252 C 384 262 388 272 384 281 C 380 285 374 285 370 282', 2.4)   # nose
head += shade('M 370 282 C 374 285 380 285 384 281 C 382 287 374 289 370 286 Z', P['skinS'])
# neck shadow under chin, done in torso. brows
BROWS = path('M 318 231 C 328 217 346 212 363 216 C 348 216 332 221 320 234 Z', P['brow'], w=1.4) + path('M 385 217 C 395 212 405 215 411 224 C 403 219 395 218 387 220 Z', P['brow'], w=1.4)
# front hair: swept side part, covers top of forehead, frames face, strands over the shoulders
hairF = ('M 298 240 C 294 200 304 166 330 150 C 360 132 404 140 424 170 C 436 190 440 220 438 250 '
         'C 436 300 440 360 452 410 C 432 400 420 380 414 350 C 410 320 414 290 414 262 '
         'C 412 236 404 214 392 198 C 372 206 340 206 316 200 C 308 210 302 224 298 240 Z')
hairF2 = 'M 300 236 C 290 270 284 330 286 400 C 290 440 300 470 312 486 C 300 430 302 360 310 300 C 312 270 306 250 300 236 Z'
head += path(hairF2, P['hair']) + path(hairF, P['hair'])
head += shade('M 330 150 C 360 132 404 140 424 170 C 404 158 372 156 352 166 C 340 172 332 182 326 196 C 322 176 322 162 330 150 Z', P['hairH'])
head += shade('M 416 262 C 414 290 410 320 414 350 C 420 380 432 400 452 410 C 440 380 432 340 430 300 Z', P['hairS'])
head += line('M 350 176 C 372 168 396 176 410 196', 1.6, P['hairS']) + line('M 326 196 C 336 184 352 178 366 176', 1.6, P['hairS'])
head += BROWS
DY = 16
def hd(b): return f'<g transform="translate(0,{DY})">{b}</g>'
parts['head'] = hd(head)
parts['hairBack'] = hd(parts['hairBack'])

# ---------------- face slots: eyes open/closed, mouths (in the head frame)
def eye(cx, cy, w, h, iris_dx=3):
    al = f'M {cx-w} {cy} C {cx-w*0.5} {cy-h} {cx+w*0.5} {cy-h} {cx+w} {cy-2} C {cx+w*0.5} {cy+h*0.7} {cx-w*0.5} {cy+h*0.7} {cx-w} {cy} Z'
    cid = f'c{cx}'
    return (f'<clipPath id="{cid}"><path d="{al}"/></clipPath><path d="{al}" fill="#fbf6f0"/>'
            f'<g clip-path="url(#{cid})"><circle cx="{cx+iris_dx}" cy="{cy-1}" r="{h*0.95}" fill="{P["iris"]}"/>'
            f'<circle cx="{cx+iris_dx}" cy="{cy-1}" r="{h*0.48}" fill="#1a0f0a"/><circle cx="{cx+iris_dx+3}" cy="{cy-4}" r="{h*0.22}" fill="#fff"/></g>'
            + line(f'M {cx-w-2} {cy+1} C {cx-w*0.5} {cy-h-1} {cx+w*0.5} {cy-h-1} {cx+w+3} {cy-3}', 3.6)
            + line(f'M {cx+w+3} {cy-3} L {cx+w+8} {cy-7}', 2.4)
            + line(f'M {cx-w*0.6} {cy+h*0.55} C {cx} {cy+h*0.8} {cx+w*0.5} {cy+h*0.6} {cx+w} {cy}', 1.2, P['skinS']))
def eyeC(cx, cy, w, h):
    return line(f'M {cx-w-2} {cy+2} C {cx-w*0.4} {cy+h*0.6} {cx+w*0.5} {cy+h*0.6} {cx+w+3} {cy}', 3.2) + line(f'M {cx+w+3} {cy} L {cx+w+8} {cy-3}', 2.2)
eyes_open = eye(339, 243, 17, 11) + eye(395, 243, 12, 9.5, 2)
eyes_closed = eyeC(339, 243, 17, 11) + eyeC(395, 243, 12, 9.5)
mouth = {
    'rest': path('M 352 310 C 358 306 364 305 368 307 C 372 305 378 306 384 310 C 378 312 372 313 368 312 C 362 313 356 312 352 310 Z', P['lip'], w=1.2)
            + path('M 354 311 C 362 320 378 320 383 311 C 376 313 362 313 354 311 Z', P['lip'], w=1.2) + line('M 353 310 C 362 312 376 312 384 310', 1.4, P['lipS']),
    'm': path('M 352 311 C 360 307 376 307 384 311 C 376 316 360 316 352 311 Z', P['lip'], w=1.2) + line('M 352 311 L 384 311', 1.6, P['lipS']),
    'e': path('M 350 309 C 360 304 376 304 386 309 C 380 320 358 320 350 309 Z', '#5a1e22', w=1.4) + path('M 353 309 C 362 306 376 306 383 309 L 381 312 C 372 310 362 310 355 312 Z', '#fff', False),
    'a': path('M 352 307 C 360 302 376 302 384 307 C 384 320 376 328 368 328 C 360 328 352 320 352 307 Z', '#5a1e22', w=1.4) + path('M 355 307 C 362 304 374 304 381 307 L 379 311 C 372 309 362 309 357 311 Z', '#fff', False)
         + path('M 358 322 C 364 318 374 318 378 322 C 374 326 362 326 358 322 Z', '#c0606a', False),
    'o': path('M 358 306 C 364 302 374 302 378 306 C 382 314 378 324 368 324 C 358 324 354 314 358 306 Z', '#5a1e22', w=1.4),
}

def up10(b): return f'<g transform="translate(0,-10)">{b}</g>'
mouth = {k: hd(up10(v)) for k, v in mouth.items()}
eyes_open = hd(eyes_open); eyes_closed = hd(eyes_closed)
def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>'

os.makedirs(OUT, exist_ok=True)
for k, b in {**parts, **parts_extra}.items(): open(f'{OUT}/{k}.svg', 'w').write(svg(b))
open(f'{OUT}/eyes_open.svg', 'w').write(svg(eyes_open)); open(f'{OUT}/eyes_closed.svg', 'w').write(svg(eyes_closed))
for k, b in mouth.items(): open(f'{OUT}/m_{k}.svg', 'w').write(svg(b))

jL, jR = aL[3], aR[3]
J = dict(torso=(356, 960), head=(358, 330 + DY), legL=(320, 970), legR=(384, 970), hairBack=(358, 330 + DY))
def part(name, parent, joint, z, pj=None):
    return dict(name=name, img=name + '.svg', pivot=list(joint), at=list(pj or joint), parent=parent, z=z)
char = dict(origin=[356, 1470], scale=1, faceSlot='head', parts=[
    part('legL', None, J['legL'], 1, J['legL']), part('legR', None, J['legR'], 1, J['legR']),
    part('torso', None, J['torso'], 5),
    part('hairBack', 'head', J['hairBack'], 0),
    part('head', 'torso', J['head'], 8),
    part('armL', 'torso', jL['arm'], 6), part('foreArmL', 'armL', jL['fore'], 6), part('handL', 'foreArmL', jL['hand'], 7),
    part('armR', 'torso', jR['arm'], 3), part('foreArmR', 'armR', jR['fore'], 3), part('handR', 'foreArmR', jR['hand'], 3)],
    face=dict(eyes=[0, 0], mouth=[0, 0]), mouths={k: f'm_{k}.svg' for k in mouth}, eyes=dict(open='eyes_open.svg', closed='eyes_closed.svg'), extra=['handRopen.svg'], shared=True)
json.dump(char, open(f'{OUT}/char.json', 'w'), indent=1)

# flat preview (rest pose)
order = ['hairBack', 'legL', 'legR', 'armR', 'foreArmR', 'handR', 'torso', 'armL', 'foreArmL', 'handL', 'head']
prev = ''.join(parts[k] for k in order) + eyes_open + mouth['rest']
open(f'{OUT}/preview.svg', 'w').write(svg(f'<rect width="{W}" height="{H}" fill="#9a6a55"/>' + prev))
import cairosvg
cairosvg.svg2png(url=f'{OUT}/preview.svg', write_to=f'{OUT}/preview.png', output_width=W, output_height=H)
