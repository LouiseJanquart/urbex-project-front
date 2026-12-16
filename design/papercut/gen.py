import math, random, sys
random.seed(7)

PAL = dict(sky_top='#4f9e84', sky_bot='#2b6a58', glow='#e9f2c8',
           l1='#2c7060', l2='#205748', l3='#17443a', l4='#10312a', l5='#0a201c', ink='#06140f',
           amber='#f5b94e', tag='#8ad67e')

def leaf(x, y, L, W, ang):
    # pointed leaf from base (0,0) toward -y, rotated ang degrees
    return (f'<path transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})" '
            f'd="M0 0 C{W*0.9:.1f} {-L*0.25:.1f} {W*0.6:.1f} {-L*0.8:.1f} 0 {-L:.1f} '
            f'C{-W*0.6:.1f} {-L*0.8:.1f} {-W*0.9:.1f} {-L*0.25:.1f} 0 0Z"/>')

def frond(x, y, ang, n, L, W, spread=26):
    return frond_(x, y, ang, n, L, W, spread)

def frond_(x, y, ang, n, L, W, spread):
    # cluster of leaves fanning from a point
    out = []
    for i in range(n):
        a = ang + (i - (n-1)/2) * spread + random.uniform(-6, 6)
        l = L * random.uniform(0.75, 1.1)
        out.append(leaf(x, y, l, W * random.uniform(0.8, 1.1), a))
    return ''.join(out)

def vine(x, y0, y1, side=1, leaves=5, s=1.0):
    out = [f'<path d="M{x} {y0} C{x+18*side} {(y0+y1)/2} {x-14*side} {(y0+y1)/2} {x+4*side} {y1}" '
           f'fill="none" stroke="currentColor" stroke-width="{7*s}" stroke-linecap="round"/>']
    for i in range(leaves):
        t = (i+1)/(leaves+1)
        yy = y0 + (y1-y0)*t
        out.append(leaf(x + 4*side, yy, 46*s, 22*s, 180 + (55 if i % 2 else -55)))
    out.append(leaf(x + 4*side, y1 - 4, 60*s, 28*s, 180))
    return ''.join(out)

DEFS = f'''<defs>
 <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAL['sky_top']}"/><stop offset="1" stop-color="{PAL['sky_bot']}"/></linearGradient>
 <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{PAL['glow']}" stop-opacity=".95"/><stop offset=".35" stop-color="{PAL['glow']}" stop-opacity=".45"/><stop offset="1" stop-color="{PAL['glow']}" stop-opacity="0"/></radialGradient>
 <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff3c9" stop-opacity=".95"/><stop offset=".25" stop-color="{PAL['amber']}" stop-opacity=".7"/><stop offset="1" stop-color="{PAL['amber']}" stop-opacity="0"/></linearGradient>
 <radialGradient id="spot" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{PAL['amber']}" stop-opacity=".55"/><stop offset="1" stop-color="{PAL['amber']}" stop-opacity="0"/></radialGradient>
 <radialGradient id="vig" cx="0.5" cy="0.45" r="0.75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
 <filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#020a08" flood-opacity=".6"/></filter>
 <filter id="shs" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#020a08" flood-opacity=".55"/></filter>
 <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .5 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
</defs>'''

def scene(W=1024, H=1024, gy=0, extra_bottom=False):
    """Layers for a 1024-wide scene; building drawn in a 1024 block starting at gy."""
    random.seed(7)
    def T(s):  # shift block
        return f'<g transform="translate(0 {gy})">{s}</g>'
    L = {}
    L['back'] = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
                 + T(f'<circle cx="560" cy="380" r="430" fill="url(#glow)"/>'))
    # distant ruined skyline + trees
    sky = ('M0 560 C40 520 70 470 110 480 C140 440 170 400 205 430 L205 330 L232 318 L240 270 L268 282 L272 410 '
           'C300 400 330 360 360 380 C380 300 420 300 440 350 C470 330 500 360 520 350 '
           'L520 230 L548 210 L552 160 L566 150 L580 168 L584 220 L606 236 L606 350 '
           'C640 330 680 360 700 340 C730 300 770 310 790 350 L792 260 L818 250 L826 290 L846 300 L848 380 '
           'C890 360 930 410 970 380 C1000 370 1015 390 1024 400 L1024 1024 L0 1024Z')
    L['far'] = T(f'<path d="{sky}" fill="{PAL["l1"]}"/>'
                 + ''.join(f'<rect x="{x}" y="{y}" width="12" height="20" rx="6" fill="{PAL["sky_bot"]}" opacity=".9"/>' for x,y in [(558,190),(558,250),(803,300),(228,350)]))
    # main ruin facade with openings (evenodd holes = backlight shows through)
    fac = ('M226 1024 L226 486 L262 470 L268 412 L318 398 L330 344 L388 330 L398 292 L452 280 L474 306 '
           'L520 270 L566 276 L584 244 L650 258 L664 300 L724 312 L736 376 L772 384 L778 460 L800 470 L800 1024Z '
           'M476 462 L476 384 A52 52 0 0 1 580 384 L580 462Z '
           'M650 438 L650 398 A26 26 0 0 1 702 398 L702 438Z '
           'M300 1024 L300 628 A84 84 0 0 1 468 628 L468 1024Z')
    bricks = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="4" fill="{PAL["l3"]}"/>'
                     for x,y,w in [(610,520,56),(680,520,40),(640,548,48),(262,540,30),(724,600,44),(500,500,46),(740,780,40),(620,850,52)])
    crack = f'<path d="M560 276 L552 316 L566 334 L556 360" fill="none" stroke="{PAL["l3"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    sill = f'<rect x="464" y="460" width="128" height="16" rx="4" fill="{PAL["l3"]}"/>'
    # arch rim (a separate thin paper layer, lighter) around the door
    rim = (f'<path fill-rule="evenodd" fill="{PAL["l1"]}" d="M284 1024 L284 628 A100 100 0 0 1 484 628 L484 1024Z '
           f'M300 1024 L300 628 A84 84 0 0 1 468 628 L468 1024Z"/>')
    L['inner'] = T('<path d="M300 1024 L300 628 A84 84 0 0 1 468 628 L468 1024Z" fill="#5f9f85"/>'
                   '<path d="M476 462 L476 384 A52 52 0 0 1 580 384 L580 462Z" fill="#6aa88c"/>'
                   '<ellipse cx="384" cy="760" rx="150" ry="260" fill="url(#glow)"/>'
                   '<ellipse cx="528" cy="420" rx="70" ry="70" fill="url(#glow)" opacity=".8"/>')
    L['ruin'] = T(f'<path fill-rule="evenodd" d="{fac}" fill="{PAL["l2"]}"/>' + bricks + crack + sill + rim)
    # graffiti tag, lit by the flashlight
    tag = (f'<g fill="none" stroke="{PAL["tag"]}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M690 560 a58 58 0 1 1 -40 -14"/><path d="M612 668 L722 526"/><path d="M640 586 L692 640"/>'
           '<path d="M668 668 L670 700"/></g>')
    L['light'] = T(f'<ellipse cx="664" cy="600" rx="150" ry="140" fill="url(#spot)"/>'
                   + f'<path d="M508 688 L726 488 L780 716 L508 704Z" fill="url(#beam)" opacity=".8"/>' + tag)
    # explorer silhouette in the doorway
    exp = (f'<g fill="{PAL["ink"]}">'
           '<circle cx="384" cy="596" r="31"/>'
           '<path d="M352 590 Q356 552 392 556 Q418 560 420 584 L446 588 L444 600 L352 600Z"/>'
           '<rect x="322" y="632" width="54" height="116" rx="20"/>'
           '<path d="M356 632 Q384 618 414 632 L430 742 L350 748Z"/>'
           '<path d="M404 642 Q440 660 476 684 L470 700 Q432 684 396 676Z"/>'
           '<path d="M466 680 L506 672 L512 702 L472 708Z"/>'
           '<path d="M350 738 L396 748 L364 848 L344 932 L310 932 L334 842Z"/>'
           '<path d="M380 742 L430 738 L438 840 L462 928 L428 934 L406 848Z"/>'
           '</g>')
    L['explorer'] = T(exp)
    # mid foliage (sides + hanging vines)
    mid = [f'<g fill="{PAL["l3"]}" color="{PAL["l3"]}">']
    mid.append(frond(60, 780, 38, 5, 280, 62, 20))
    mid.append(frond(966, 740, -38, 5, 270, 62, 20))
    mid.append(vine(150, -20, 330, 1, 5, 1.1))
    mid.append(vine(860, -20, 280, -1, 4, 1.0))
    mid.append(f'<path d="M0 0 L1024 0 L1024 70 C930 110 860 60 760 96 C680 124 620 80 540 104 C460 128 400 76 320 100 C240 124 150 70 0 110Z"/>')
    mid.append('</g>')
    L['mid'] = T(''.join(mid))
    # front foliage + ground (darkest, closest)
    fr = [f'<g fill="{PAL["l5"]}" color="{PAL["l5"]}">']
    fr.append(frond(-20, 1010, 32, 6, 420, 84, 17))
    fr.append(frond(1044, 1000, -32, 6, 400, 84, 17))
    fr.append(frond(230, 1050, 8, 4, 190, 50, 22))
    fr.append(frond(740, 1060, -6, 4, 210, 50, 22))
    fr.append(vine(70, -20, 420, 1, 6, 1.25))
    fr.append(vine(950, -20, 380, -1, 6, 1.2))
    fr.append('<path d="M0 900 C120 880 200 930 320 910 C440 890 520 940 640 916 C760 892 880 930 1024 900 L1024 1024 L0 1024Z"/>')
    fr.append(f'<path d="M0 0 L1024 0 L1024 30 C900 60 800 20 700 46 C600 70 520 24 420 44 C320 64 220 20 120 50 C70 64 30 50 0 60Z"/>')
    fr.append('</g>')
    L['front'] = T(''.join(fr))
    return L

def icon():
    L = scene()
    body = (L['back'] + f'<g filter="url(#sh)">{L["far"]}</g>' + L['inner'] + f'<g filter="url(#sh)">{L["ruin"]}</g>'
            + L['light'] + f'<g filter="url(#shs)">{L["explorer"]}</g>'
            + f'<g filter="url(#sh)">{L["mid"]}</g>' + f'<g filter="url(#sh)">{L["front"]}</g>'
            + '<rect width="1024" height="1024" fill="url(#vig)"/>'
            + '<rect width="1024" height="1024" filter="url(#grain)" opacity=".07"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">{DEFS}{body}</svg>'



def backdrop_module(path):
    import json
    L = scene()
    vb = 'viewBox="0 0 1024 2048" preserveAspectRatio="xMidYMin slice"'
    ground = f'<rect x="-200" y="1000" width="1424" height="1100" fill="{PAL["l5"]}"/>'
    layers = [
        (0, DEFS + L['back'] + f'<rect y="1024" width="1024" height="1024" fill="{PAL["sky_bot"]}"/>', ''),
        (0.15, L['far'] + f'<rect y="1000" width="1024" height="1048" fill="{PAL["l1"]}"/>', 'sh'),
        (0.3, L['inner'] + L['ruin'], 'sh'),
        (0.3, L['light'], 'beam'),
        (0.4, L['explorer'], 'shs'),
        (0.65, L['mid'], 'sh'),
        (1.0, L['front'] + ground, 'sh'),
    ]
    out = []
    for d, body, kind in layers:
        filt = f' filter="url(#{kind})"' if kind in ('sh', 'shs') else ''
        cls = ' class="pc-beam"' if kind == 'beam' else ''
        out.append({'depth': d, 'svg': f'<svg xmlns="http://www.w3.org/2000/svg" {vb} aria-hidden="true"><g{filt}{cls}>{body}</g></svg>'})
    with open(path, 'w') as f:
        f.write('// Généré par design/gen.py : décor en papier découpé (mêmes plans que l\'icône).\n')
        f.write('// depth = amplitude de parallaxe, 0 = fond fixe, 1 = premier plan.\n')
        f.write('export default ' + json.dumps(out, ensure_ascii=False) + '\n')

if __name__ == '__main__':
    open(sys.argv[1], 'w').write(icon())
    if len(sys.argv) > 2: backdrop_module(sys.argv[2])
