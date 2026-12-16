"""Décor et icône « papier découpé » : un seul aplat de couleur par plan.
Pas de dégradé, de lueur ni de détail posé sur un plan : les détails sont des trous
découpés dans le plan (on voit le plan de derrière à travers)."""
import math, random, sys, json

# du fond (la lumière) vers l'avant : chaque plan plus sombre
PALETTES = {
    'jour': ['#dbe9c6', '#a3cba8', '#6aa08a', '#3f7464', '#234a40'],
    'nuit': ['#b7dcb4', '#5e9c82', '#3a7564', '#22503f', '#10302a'],
}
PAL = PALETTES['nuit']
#        0 lumière   1 lointain  2 ruine    3 milieu   4 avant

def leaf(x, y, L, W, ang):
    return (f'M{x:.1f} {y:.1f} ' + ' '.join(
        f'{c}' for c in []) ) if False else _leaf(x, y, L, W, ang)

def _rot(px, py, a):
    r = math.radians(a); return (px*math.cos(r) - py*math.sin(r), px*math.sin(r) + py*math.cos(r))

def _leaf(x, y, L, W, ang):
    pts = [(W*0.9, -L*0.25), (W*0.6, -L*0.8), (0, -L), (-W*0.6, -L*0.8), (-W*0.9, -L*0.25), (0, 0)]
    q = [_rot(px, py, ang) for px, py in pts]
    q = [(x+px, y+py) for px, py in q]
    return (f'M{x:.1f} {y:.1f} C{q[0][0]:.1f} {q[0][1]:.1f} {q[1][0]:.1f} {q[1][1]:.1f} {q[2][0]:.1f} {q[2][1]:.1f} '
            f'C{q[3][0]:.1f} {q[3][1]:.1f} {q[4][0]:.1f} {q[4][1]:.1f} {x:.1f} {y:.1f}Z')

def frond(x, y, ang, n, L, W, spread):
    return ' '.join(_leaf(x, y, L*random.uniform(.8, 1.08), W*random.uniform(.85, 1.1),
                          ang + (i-(n-1)/2)*spread + random.uniform(-5, 5)) for i in range(n))

def vine(x, y0, y1, side, n, s):
    # tige = fin ruban plein (pas de trait), feuilles alternées
    w = 4*s
    d = [f'M{x-w} {y0} C{x+18*side-w} {(y0+y1)/2} {x-14*side-w} {(y0+y1)/2} {x+4*side-w} {y1} '
         f'L{x+4*side+w} {y1} C{x-14*side+w} {(y0+y1)/2} {x+18*side+w} {(y0+y1)/2} {x+w} {y0}Z']
    for i in range(n):
        yy = y0 + (y1-y0)*(i+1)/(n+1)
        d.append(_leaf(x+4*side, yy, 46*s, 22*s, 180 + (55 if i % 2 else -55)))
    d.append(_leaf(x+4*side, y1-4, 60*s, 28*s, 180))
    return ' '.join(d)

DEFS = '''<defs>
 <filter id="pc-sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#0b1f1a" flood-opacity=".45"/></filter>
 <mask id="pc-tag" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="2048">
  <rect width="1024" height="2048" fill="#fff"/>
  <g fill="none" stroke="#000" stroke-width="14" stroke-linecap="round" stroke-linejoin="round">
   <path d="M690 560 a58 58 0 1 1 -40 -14"/><path d="M612 668 L722 526"/><path d="M640 586 L692 640"/>
  </g>
 </mask>
</defs>'''

def scene():
    random.seed(7)
    P = {}
    P[0] = '<rect x="-300" y="-300" width="1624" height="2648"/>'
    sky = ('M-300 560 L0 560 C40 520 70 470 110 480 C140 440 170 400 205 430 L205 330 L232 318 L240 270 L268 282 L272 410 '
           'C300 400 330 360 360 380 C380 300 420 300 440 350 C470 330 500 360 520 350 '
           'L520 230 L548 210 L552 160 L566 150 L580 168 L584 220 L606 236 L606 350 '
           'C640 330 680 360 700 340 C730 300 770 310 790 350 L792 260 L818 250 L826 290 L846 300 L848 380 '
           'C890 360 930 410 970 380 C1000 370 1015 390 1024 400 L1324 400 L1324 2348 L-300 2348Z '
           # fenêtres découpées dans les tours lointaines
           'M552 190 h12 v22 h-12Z M552 250 h12 v22 h-12Z M800 300 h12 v22 h-12Z')
    P[1] = f'<path fill-rule="evenodd" d="{sky}"/>'  # trous = fenêtres
    fac = ('M226 1100 L226 486 L262 470 L268 412 L318 398 L330 344 L388 330 L398 292 L452 280 L474 306 '
           'L520 270 L566 276 L584 244 L650 258 L664 300 L724 312 L736 376 L772 384 L778 460 L800 470 L800 1100Z '
           'M476 462 L476 384 A52 52 0 0 1 580 384 L580 462Z '
           'M650 438 L650 398 A26 26 0 0 1 702 398 L702 438Z '
           'M300 1100 L300 628 A84 84 0 0 1 468 628 L468 1100Z')
    P[2] = f'<path fill-rule="evenodd" mask="url(#pc-tag)" d="{fac}"/>'
    # plan du milieu : explorateur (même couleur que son plan) + feuillages latéraux + lianes
    exp = ('M353 596 A31 31 0 1 0 415 596 A31 31 0 1 0 353 596Z '
           'M352 590 Q356 552 392 556 Q418 560 420 584 L446 588 L444 600 L352 600Z '
           'M342 632 h14 Q384 618 414 632 L430 742 L350 748 L350 748 Q322 748 322 728 V652 Q322 632 342 632Z '
           'M404 642 Q440 660 476 684 L470 700 Q432 684 396 676Z '
           'M466 680 L506 672 L512 702 L472 708Z '
           'M350 738 L396 748 L364 848 L344 932 L310 932 L334 842Z '
           'M380 742 L430 738 L438 840 L462 928 L428 934 L406 848Z')
    mid = ' '.join([frond(60, 780, 38, 5, 280, 62, 20), frond(966, 740, -38, 5, 270, 62, 20),
                    vine(150, -20, 330, 1, 5, 1.1), vine(860, -20, 280, -1, 4, 1.0),
                    'M-300 -300 L1324 -300 L1324 70 C930 110 860 60 760 96 C680 124 620 80 540 104 '
                    'C460 128 400 76 320 100 C240 124 150 70 -300 110Z'])
    P[3] = split(exp + ' ' + mid)
    front = ' '.join([frond(-20, 1010, 32, 6, 420, 84, 17), frond(1044, 1000, -32, 6, 400, 84, 17),
                      frond(230, 1050, 8, 4, 190, 50, 22), frond(740, 1060, -6, 4, 210, 50, 22),
                      vine(70, -20, 420, 1, 6, 1.25), vine(950, -20, 380, -1, 6, 1.2),
                      'M-300 900 L0 900 C120 880 200 930 320 910 C440 890 520 940 640 916 C760 892 880 930 1024 900 '
                      'L1324 900 L1324 2348 L-300 2348Z',
                      'M-300 -300 L1324 -300 L1324 30 C900 60 800 20 700 46 C600 70 520 24 420 44 C320 64 220 20 120 50 '
                      'C70 64 30 50 -300 60Z'])
    P[4] = split(front)
    return P

import re
def split(d):
    parts = re.findall(r'M[^M]*', d)
    return ''.join(f'<path d="{p.strip()}"/>' for p in parts)

def layer(i, body, shadow=True):
    f = ' filter="url(#pc-sh)"' if shadow and i > 0 else ''
    return f'<g fill="{PAL[i]}"{f}>{body}</g>'

def icon():
    P = scene()
    body = ''.join(layer(i, P[i]) for i in range(5))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">{DEFS}{body}</svg>'

def backdrop_module(path):
    P = scene()
    vb = 'viewBox="0 0 1024 2048" preserveAspectRatio="xMidYMin slice"'
    depth = [0, 0.15, 0.3, 0.5, 1.0]
    out = [{'depth': depth[i], 'svg': f'<svg xmlns="http://www.w3.org/2000/svg" {vb} aria-hidden="true">'
            + (DEFS if i == 0 else '') + layer(i, P[i]) + '</svg>'} for i in range(5)]
    with open(path, 'w') as f:
        f.write("// Généré par design/papercut/gen.py : décor en papier découpé, un aplat de couleur par plan.\n")
        f.write("// depth = amplitude de parallaxe, 0 = fond fixe, 1 = premier plan.\n")
        f.write('export default ' + json.dumps(out, ensure_ascii=False) + '\n')

if __name__ == '__main__':
    if len(sys.argv) > 3: PAL[:] = PALETTES[sys.argv[3]]
    open(sys.argv[1], 'w').write(icon())
    if len(sys.argv) > 2 and sys.argv[2]: backdrop_module(sys.argv[2])
