"""Décor et icône « papier découpé » : un seul aplat de couleur par plan.
Pas de dégradé, de lueur ni de détail posé sur un plan : les détails sont des trous
découpés dans le plan (on voit le plan de derrière à travers)."""
import math, random, sys, json

# du fond (la lumière) vers l'avant : chaque plan plus sombre
PALETTES = {
    'jour': ['#dbe9c6', '#a3cba8', '#6aa08a', '#3f7464', '#234a40'],
    'nuit': ['#4fae8c', '#2a7f68', '#1b5c4d', '#103b33', '#071816'],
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


def _bez(p0, p1, p2, t):
    return ((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0], (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1])

def ribbon(p0, p1, p2, w0, w1=None, n=40):
    """Ruban plein le long d'une courbe quadratique (liane), largeur w0 -> w1."""
    w1 = w0 if w1 is None else w1
    pts = [_bez(p0, p1, p2, i/n) for i in range(n+1)]
    up, dn = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i-1, 0)]; b = pts[min(i+1, n)]
        dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy/L, dx/L; w = (w0 + (w1-w0)*i/n)/2
        up.append((x+nx*w, y+ny*w)); dn.append((x-nx*w, y-ny*w))
    poly = up + dn[::-1]
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in poly) + 'Z'

def drop(x, y, L, W, lean=0):
    """Feuille pendante : attachée en pointe, ventrue, pointe effilée en bas."""
    tx = x + lean
    return (f'M{x:.1f} {y:.1f} C{x+W*0.75:.1f} {y+L*0.22:.1f} {tx+W*0.55:.1f} {y+L*0.7:.1f} {tx:.1f} {y+L:.1f} '
            f'C{tx-W*0.55:.1f} {y+L*0.7:.1f} {x-W*0.75:.1f} {y+L*0.22:.1f} {x:.1f} {y:.1f}Z')

def vine_loop(a, b, sag, w, drops):
    """Liane qui pend en boucle entre deux points, avec des feuilles en goutte."""
    c = ((a[0]+b[0])/2, max(a[1], b[1]) + sag)
    d = [ribbon(a, c, b, w)]
    for t, L, W, lean in drops:
        x, y = _bez(a, c, b, t)
        d.append(drop(x, y - w*0.3, L, W, lean))
    return ' '.join(d)

def canopy(y0, drips, seed):
    """Bord de feuillage en haut, avec de longues pointes qui pendent."""
    rnd = random.Random(seed)
    d = [f'M-300 -300 L1324 -300 L1324 {y0}']
    x = 1080
    while x > -60:
        w = rnd.uniform(*drips[1]); L = rnd.uniform(*drips[0]) if rnd.random() < .75 else rnd.uniform(8, 20)
        xl = x - w; xm = x - w/2 + rnd.uniform(-w*.15, w*.15)
        d.append(f'C{x:.1f} {y0+L*0.55:.1f} {xm+w*0.12:.1f} {y0+L*0.85:.1f} {xm:.1f} {y0+L:.1f} '
                 f'C{xm-w*0.12:.1f} {y0+L*0.85:.1f} {xl:.1f} {y0+L*0.55:.1f} {xl:.1f} {y0}')
        x = xl
    d.append('L-300 ' + str(y0) + 'Z')
    return ' '.join(d)

LEAF = [  # feuille de référence : base (0,0), pointe vers (0,-1), pointe recourbée
    ((0.20, -0.04), (0.44, -0.24), (0.42, -0.52)),
    ((0.40, -0.78), (0.20, -0.93), (-0.07, -1.0)),
    ((0.00, -0.88), (-0.12, -0.78), (-0.26, -0.64)),
    ((-0.42, -0.48), (-0.36, -0.16), (0.0, 0.0)),
]

def broad(x, y, L, W, ang, bend=0.25):
    """Grande feuille large à pointe recourbée (inspirée de la 1re icône)."""
    sx = (W / L) * (1 if bend >= 0 else -1) * 2.2
    def P(px, py):
        rx, ry = _rot(px * L * sx, py * L, ang)
        return f'{x+rx:.1f} {y+ry:.1f}'
    return f'M{x:.1f} {y:.1f} ' + ' '.join('C' + ' '.join(P(*p) for p in seg) for seg in LEAF) + 'Z'

def leaves(spec, mirror=False):
    out = []
    for x, y, L, W, a in spec:
        if mirror: x, a = 1024 - x, -a
        out.append(broad(x, y, L, W, a, 0.22 if a >= 0 else -0.22))
    return ' '.join(out)

def bush(x, y, ang, n, L, W, spread, seed, bend=0.25):
    rnd = random.Random(seed)
    return ' '.join(broad(x, y, L*rnd.uniform(.82, 1.05), W*rnd.uniform(.9, 1.1),
                          ang + (i-(n-1)/2)*spread + rnd.uniform(-4, 4), bend*(1 if i % 2 else -1)) for i in range(n))

def fern(x, y, L, ang, n, s=1.0):
    """Fougère : tige et folioles par paires."""
    d = [ribbon((x, y), (x + _rot(0, -L/2, ang)[0] + 10*s, y + _rot(0, -L/2, ang)[1]),
                (x + _rot(0, -L, ang)[0], y + _rot(0, -L, ang)[1]), 9*s, 3*s)]
    for i in range(n):
        t = 0.2 + 0.75*i/n; l = 70*s*(1 - 0.6*i/n)
        px, py = x + _rot(0, -L*t, ang)[0], y + _rot(0, -L*t, ang)[1]
        d.append(_leaf(px, py, l, l*0.42, ang - 58)); d.append(_leaf(px, py, l, l*0.42, ang + 58))
    d.append(_leaf(x + _rot(0, -L, ang)[0], y + _rot(0, -L, ang)[1] + 6, 46*s, 20*s, ang))
    return ' '.join(d)

DEFS = '''<defs>
 <filter id="pc-sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#0b1f1a" flood-opacity=".45"/></filter>
 <mask id="pc-tag" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="2048">
  <rect width="1024" height="2048" fill="#fff"/>
  <g fill="none" stroke="#000" stroke-width="17" stroke-linecap="round" stroke-linejoin="round">
   <path d="M690 560 a58 58 0 1 1 -40 -14"/><path d="M612 668 L722 526"/><path d="M640 586 L692 640"/>
  </g>
 </mask>
</defs>'''

MIDL = [(20, 910, 390, 112, 16), (95, 940, 300, 88, 42), (-30, 860, 300, 86, -8)]
FRONTL = [(-20, 960, 340, 98, 26), (60, 985, 290, 84, 56), (150, 995, 210, 62, 80), (-40, 900, 250, 74, 4)]
FRONTR = [(-10, 965, 320, 94, 30), (-40, 905, 240, 72, 8)]

def scene():
    random.seed(7)
    P = {}
    P[0] = '<rect x="-300" y="-300" width="1624" height="2648"/>'
    sky = ('M-300 470 L0 470 C40 470 70 470 110 480 C140 440 170 400 205 430 L205 330 L232 318 L240 270 L268 282 L272 410 '
           'C300 400 330 360 360 380 C380 300 420 300 440 350 C470 330 500 360 520 350 '
           'L520 230 L548 210 L552 160 L566 150 L580 168 L584 220 L606 236 L606 350 '
           'C640 330 680 360 700 340 C730 300 770 310 790 350 L792 260 L818 250 L826 290 L846 300 L848 380 '
           'C890 360 930 410 970 380 C1000 370 1015 390 1024 400 L1324 400 L1324 2348 L-300 2348Z '
           # fenêtres découpées dans les tours lointaines
           'M552 190 h12 v22 h-12Z M552 250 h12 v22 h-12Z M800 300 h12 v22 h-12Z')
    P[1] = f'<path fill-rule="evenodd" d="{sky}"/>'  # trous = fenêtres
    fac = ('M226 1100 L226 486 L262 470 L268 412 L318 398 L330 344 L388 330 L398 292 L452 280 L474 306 '
           'L520 270 L566 276 L584 244 L650 258 L664 300 L724 312 L736 376 L772 384 L778 460 L800 470 L800 1100Z '
           'M476 484 L476 406 A52 52 0 0 1 580 406 L580 484Z '
           'M650 462 L650 422 A26 26 0 0 1 702 422 L702 462Z '
           'M300 1100 L300 628 A84 84 0 0 1 468 628 L468 1100Z')
    P[2] = f'<path fill-rule="evenodd" d="{fac}"/>'
    # plan du milieu : explorateur (même couleur que son plan) + feuillages latéraux + lianes
    exp = ('M353 596 A31 31 0 1 0 415 596 A31 31 0 1 0 353 596Z '
           'M352 590 Q356 552 392 556 Q418 560 420 584 L446 588 L444 600 L352 600Z '
           'M342 632 h14 Q384 618 414 632 L430 742 L350 748 L350 748 Q322 748 322 728 V652 Q322 632 342 632Z '
           'M404 642 Q440 660 476 684 L470 700 Q432 684 396 676Z '
           'M466 680 L506 672 L512 702 L472 708Z '
           'M350 738 L396 748 L364 848 L344 932 L310 932 L334 842Z '
           'M380 742 L430 738 L438 840 L462 928 L428 934 L406 848Z')
    mid = ' '.join([
        canopy(60, ((40, 150), (55, 95)), 11),
        vine_loop((110, 50), (450, 70), 170, 15, [(.3, 70, 28, -4), (.55, 96, 32, 4), (.8, 60, 24, 0)]),
        vine_loop((610, 60), (940, 50), 140, 14, [(.25, 66, 26, 4), (.6, 88, 30, -3)]),
        leaves(MIDL), leaves(MIDL, True),
        fern(268, 900, 320, -12, 7, 1.0),
    ])
    tag = ('<g fill="none" stroke="currentColor" stroke-width="17" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M690 560 a58 58 0 1 1 -40 -14"/><path d="M612 668 L722 526"/><path d="M640 586 L692 640"/>'
           '<path d="M668 668 L670 702"/></g>')
    P[3] = split(exp + ' ' + mid) + tag
    front = ' '.join([
        canopy(22, ((20, 85), (70, 120)), 21),
        vine_loop((-40, 30), (330, 20), 200, 20, [(.35, 70, 30, 4), (.62, 90, 34, -4)]),
        vine_loop((700, 20), (1070, 40), 220, 20, [(.4, 80, 32, 4), (.7, 64, 28, -3)]),
        ribbon((200, 20), (232, 200), (205, 330), 16, 9), drop(205, 326, 92, 42, -6),
        ribbon((830, 20), (800, 170), (822, 270), 15, 9), drop(822, 266, 80, 38, 5),
        leaves(FRONTL), leaves(FRONTR, True),
        'M-300 905 L0 905 C150 875 260 925 400 908 C540 892 640 935 780 912 C880 896 960 915 1024 902 '
        'L1324 902 L1324 2348 L-300 2348Z',
    ])
    P[4] = split(front)
    return P

import re
def split(d):
    parts = re.findall(r'M[^M]*', d)
    return ''.join(f'<path d="{p.strip()}"/>' for p in parts)

def layer(i, body, shadow=True):
    f = ' filter="url(#pc-sh)"' if shadow and i > 0 else ''
    return f'<g fill="{PAL[i]}" color="{PAL[i]}"{f}>{body}</g>'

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
