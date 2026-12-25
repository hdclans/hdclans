"""Draws the fixed scenes of the profile README into assets/. Run: python3 scripts/scenes.py"""
import random
from pathlib import Path

from kit import BANDS, Svg, at

OUT = Path(__file__).parent.parent / "assets"
LOGO = ("M0 0h110v390H0zM108 140h82v110h-82zM240.6 0a106 106 0 0 1 53.9 15.1c17 10 32.4 24.6 45.2 42.8s23 39.7 29.9 63.2"
        "A264 264 0 0 1 380 195c0 25.3-3.5 50.4-10.4 74-6.9 23.4-17 44.9-29.9 63.1a148 148 0 0 1-45.2 42.8c-17 10-35.4 "
        "15.1-53.9 15.1H190V280h21.3q11.8 0 22.7-6.6a63 63 0 0 0 19-18.6q8.3-12 12.6-27.6a119 119 0 0 0 0-64.4 95 95 0 0 "
        "0-12.6-27.6 63 63 0 0 0-19-18.6 44 44 0 0 0-22.7-6.6H190V0z")
IN, OUT_, BOTH = "cubic-bezier(.45,0,.9,.55)", "cubic-bezier(.1,.45,.55,1)", "cubic-bezier(.5,0,.4,1)"


# Banner

def rail(s, y, scale=3):
    s.defs["rail"] = (f'<pattern id="rail" width="{8 * scale}" height="{6 * scale}" patternUnits="userSpaceOnUse">'
                      f'{s.sprite("rail", 0, 0, scale)}</pattern>')
    return s.group(s.rect(0, 0, s.w, 6 * scale, "url(#rail)"), 0, y)


def banner(theme, mobile):
    w, h = (720, 560) if mobile else (1280, 480)
    s = Svg(w, h, theme, "Hugo Daugeron, AI engineering and data science")
    left, size = (36, 104) if mobile else (88, 112)
    top = 132 if mobile else 126
    track = h - 90
    s.add(s.rect(0, 0, w, h, s.c["paper"]))

    # Line typed on a loop: a cover the colour of the paper moves away letter by letter
    lines = ["AI engineering and data science", "From the first idea to deployment", "Work-study from September 2027"]
    fs = 30 if mobile else 27
    step, base, slot = fs * 0.6, top + 98 + (92 if mobile else 74), 4.5
    loop = slot * len(lines)
    for i, line in enumerate(lines):
        a, full = i * slot, step * len(line)
        s.show(f"line{i}", loop, a, a + slot)
        away = [(0, at(0)), (a + 0.3, at(0), f"steps({len(line)},end)"), (a + 1.7, at(full)),
                (a + 3.8, at(full), f"steps({len(line)},end)"), (a + 4.3, at(0)), (loop, at(0))]
        s.anim(f"type{i}", loop, away)
        cover = s.group(s.rect(0, -fs, full + 4, fs * 1.5, s.c["paper"]) + s.rect(4, -fs * 0.8, fs * 0.5, fs, BANDS[2]),
                        left, base, f"type{i}")
        text = s.text(line, left, base, fs, s.c["muted"], "m5")
        s.add(f'<g class="line{i}{" moving" if i else ""}">{text}<g class="moving">{cover}</g></g>')

    # Construction grid, drawn once
    if mobile:
        lines = ["M20 0v330", "M0 34h720", "M534 34v260", "M700 0v330", "M534 230h166"]
        arcs = ["M600 34a100 100 0 0 1 100 100"]
        dots = [(20, 34), (534, 34), (700, 230)]
        logo = (554, 78, 0.345)
    else:
        lines = ["M56 0v390", "M0 40h1280", "M740 0v390", "M800 40v240", "M920 40v80", "M1160 0v390", "M1220 40v240",
                 "M740 120h120", "M740 200h60", "M740 280h180", "M1100 120h180", "M1160 200h60", "M1100 280h180"]
        arcs = ["M860 40a60 60 0 0 1 60 60", "M740 260a60 60 0 0 0 60-60", "M1160 330a120 130 0 0 1 120-130"]
        dots = [(56, 40), (740, 40), (740, 280), (1160, 120), (1220, 200)]
        logo = (952, 82, 0.43)
    for i, d in enumerate(lines + arcs):
        s.anim(f"g{i}", 0.9, [(0, "stroke-dashoffset:1"), (0.9, "stroke-dashoffset:0")], BOTH, False, i * 0.05)
        s.add(f'<path class="g{i}" d="{d}" pathLength="1" stroke-dasharray="1" fill="none" stroke="{s.c["line"]}" stroke-width="1.5"/>')
    for x, y in dots:
        s.add(s.rect(x - 4, y - 4, 8, 8, s.c["marker"]))

    # Name
    for i, word in enumerate(["Hugo", "Daugeron"]):
        s.anim(f"name{i}", 0.7, [(0, at(0, 130)), (0.7, at(0, 0))], "cubic-bezier(.2,.8,.2,1)", False, 0.25 + i * 0.12)
        y = top + i * 98
        s.add(s.clip(0, y - 92, w, 120, s.group(s.text(word, left, y, size, s.c["ink"], "a8", -0.035), 0, 0, f"name{i}")))

    # Monogram: its five bands arrive one by one, then are shaken when the ball flies past
    ride = 14
    bands = ""
    for i, colour in enumerate(BANDS):
        s.anim(f"in{i}", 0.5, [(0, at(-400 if i % 2 else 400)), (0.5, at())], "steps(8,end)", False, 0.5 + i * 0.12)
        hit = 5.9 - i * 0.07
        push = 46 if i % 2 else -46
        s.anim(f"push{i}", ride, [(0, at()), (hit, at(), "steps(3,end)"), (hit + 0.16, at(push), "steps(5,end)"),
                                  (hit + 0.75, at()), (ride, at())])
        band = s.group(s.rect(0, i * 78, 380, 78.5, colour), 0, 0, f"in{i}")
        bands += s.group(f'<g clip-path="url(#mono)">{band}</g>', 0, 0, f"push{i}")
    s.defs["mono"] = f'<clipPath id="mono"><path d="{LOGO}"/></clipPath>'
    s.add(f'<g transform="translate({logo[0]} {logo[1]}) scale({logo[2]})">{bands}</g>')

    # Ground in five steps
    for i, colour in enumerate(BANDS):
        s.anim(f"up{i}", 0.7, [(0, at(w)), (0.7, at())], "steps(14,end)", False, 0.4 + i * 0.09)
        start = (4 - i) * (64 if mobile else 96)
        s.add(s.group(s.rect(start, track + 18 + i * 14.4, w - start, 14.8, colour), 0, 0, f"up{i}"))

    # The ride: the ball drops into the cart, the cart hits the buffer, the ball goes back up
    start, stop, floor = 150, w - 148, track + 3 - 48
    s.add(rail(s, track), s.sprite("station", 24, track - 60, 3))
    s.anim("bump", ride, [(0, at()), (5.4, at(), "steps(2,end)"), (5.5, at(9), "steps(3,end)"), (5.9, at()), (ride, at())])
    s.add(s.group(s.sprite("buffer", 0, 0, 3), w - 72, track + 3 - 54, "bump"))
    rest = floor - 26
    s.anim("ballx", ride, [(0, at(start + 12)), (1.8, at(start + 12), IN), (5.4, at(stop + 12)), (6.6, at(stop - 190)),
                           (6.7, at(start + 12)), (ride, at(start + 12))])
    s.anim("bally", ride, [(0, at(0, -70), IN), (0.8, at(0, rest), OUT_), (1.08, at(0, rest - 46), IN), (1.36, at(0, rest)),
                           (5.4, at(0, rest), OUT_), (6.6, at(0, -70)), (ride, at(0, -70))])
    s.add(f'<g class="ballx" style="{at(start + 12)}"><g class="bally" style="{at(0, rest)}">{s.sprite("ball", 0, 0, 3)}</g></g>')
    s.anim("cart", ride, [(0, at(start)), (1.8, at(start), IN), (5.4, at(stop), OUT_), (5.9, at(stop - 34)),
                          (7.4, at(stop - 34), BOTH), (12.6, at(start)), (ride, at(start))])
    s.anim("dip", ride, [(0, at()), (0.8, at(0, 3), "steps(1,end)"), (0.95, at()), (ride, at())])
    s.anim("roll", ride, [(0, "opacity:0"), (1.9, "opacity:1"), (5.9, "opacity:0"), (7.6, "opacity:1"), (12.4, "opacity:0"),
                          (ride, "opacity:0")], "step-end")
    s.anim("turn", 0.24, [(0, "opacity:0"), (0.12, "opacity:1"), (0.24, "opacity:1")], "step-end")
    wheels = f'<g class="roll moving"><g class="turn">{s.sprite("wheel", 9, 36, 3)}{s.sprite("wheel", 45, 36, 3)}</g></g>'
    s.add(f'<g class="cart" style="{at(start, 0)}">{s.group(s.group(s.sprite("cart", 0, 0, 3) + wheels, 0, 0, "dip"), 0, floor)}</g>')
    for k in range(3):
        for j, (t, x) in enumerate([(1.9, start - 20), (5.42, stop + 60)]):
            s.show(f"dust{j}{k}", ride, t + k * 0.13, t + k * 0.13 + 0.13)
            s.add(f'<g class="dust{j}{k} moving">{s.sprite(f"dust{k}", x, track - 15, 3)}</g>')
    return s


# Project cards: a title and a 720 x 300 diagram

def card(theme, mobile, title, where, seconds, diagram, steps):
    w, h = (720, 480) if mobile else (1280, 348)
    s = Svg(w, h, theme, title.replace("\n", " "))
    s.add(s.rect(0, 0, w, h, s.c["paper"]))
    x, y, size = (32, 66, 46) if mobile else (48, 84, 46)
    for line in [title.replace("\n", " ")] if mobile else title.split("\n"):
        s.add(s.text(line, x, y, size, s.c["ink"], "a8", -0.025))
        y += 48
    s.add(s.label(where, x, y - 10, size=22))
    if not mobile:
        for i, (colour, length) in enumerate(zip(BANDS, steps)):
            s.add(s.rect(48, 244 + i * 12, length * 12, 12.4, colour))
            if i % 2 == 0:
                s.add(s.rect(48 + (length + 1 + i // 2) * 12, 244 + i * 12, 12, 12, colour))
    place = "translate(28 140) scale(.925)" if mobile else "translate(528 24)"
    s.add(f'<g transform="{place}">{diagram(s, seconds)}</g>')
    # Progress of the loop
    s.anim("bar", seconds, [(0, "transform:scaleX(0)"), (seconds, "transform:scaleX(1)")])
    s.add(s.clip(0, h - 8, w, 8, "".join(s.rect(i * w / 5, h - 8, w / 5 + 1, 8, c) for i, c in enumerate(BANDS)), "bar"))
    s.add(s.rect(0, h - 8, w, 1.5, s.c["line"]))
    return s


def screen(s, x, y, w, h, inside=""):
    foot = s.rect(x + w / 2 - 10, y + h, 20, 10, s.c["ink"]) + s.rect(x + w / 2 - 30, y + h + 10, 60, 6, s.c["ink"])
    return foot + s.box(x, y, w, h, s.c["panel"], s.c["ink"], 4) + inside


def wire(s, d):
    return f'<path d="{d}" fill="none" stroke="{s.c["marker"]}" stroke-width="4"/>'


def packet(s, cls, seconds, start, path, speed, colour, size=16):
    """Square that follows a list of points at constant speed. Returns its drawing and its arrival time."""
    t, steps = start, [(0, "opacity:0;" + at(*path[0]))]
    steps += [(start - 0.01, "opacity:0;" + at(*path[0])), (start, "opacity:1;" + at(*path[0]))]
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        t += (abs(x1 - x0) + abs(y1 - y0)) / speed
        steps.append((t, "opacity:1;" + at(x1, y1)))
    steps += [(t + 0.01, "opacity:0;" + at(*path[-1])), (seconds, "opacity:0;" + at(*path[-1]))]
    s.anim(cls, seconds, steps)
    return f'<g class="{cls} moving">{s.rect(-size / 2, -size / 2, size, size, colour)}</g>', t


def cockpit(s, T):
    ink, out, end = s.c["ink"], "", T - 0.4
    s.anim("tk", T, [(0, "opacity:0;" + at(-40)), (0.2, "opacity:0;" + at(-40), OUT_), (0.6, "opacity:1;" + at()),
                     (end, "opacity:1;" + at()), (T, "opacity:0;" + at())])
    ticket = s.box(0, 92, 150, 116, s.c["panel"], ink, 4) + "".join(
        s.rect(20, 116 + i * 24, b, 10, s.c["muted"]) for i, b in enumerate([108, 84, 56]))
    out += s.label("ticket", 0, 78)
    for y in (52, 150, 248):
        out += wire(s, f"M150 150H186V{y}H214")
    s.show("ok", T, 7, end)
    out += s.group(ticket, 0, 0, "tk") + s.group(s.sprite("check", 0, 0, 4), 102, 168, "ok")
    for r, (name, hit) in enumerate([("tickets", 6), ("past interventions", 3), ("client records", 8)]):
        y, x0 = 42 + r * 98, 220
        out += s.label(name, x0, y - 14)
        out += "".join(s.rect(x0 + i * 27, y, 21, 21, s.c["line"]) for i in range(10))
        a, pace = 0.9 + r * 0.2, 0.17
        s.anim(f"scan{r}", T, [(0, "opacity:0;" + at(0)), (a, "opacity:1;" + at(0), "steps(10,end)"),
                               (a + 10 * pace, "opacity:1;" + at(270)), (a + 10 * pace + 0.01, "opacity:0;" + at(270)),
                               (T, "opacity:0;" + at(270))])
        out += f'<g class="scan{r} moving"><rect x="{x0 - 2}" y="{y - 2}" width="25" height="25" fill="none" stroke="{ink}" stroke-width="4"/></g>'
        s.show(f"hit{r}", T, a + hit * pace, end)
        out += s.group(s.rect(x0 + hit * 27, y, 21, 21, BANDS[r]), 0, 0, f"hit{r}")
        t = 3.1 + r * 0.25
        from_, to = (x0 + hit * 27, y), (574, 82 + r * 24)
        s.anim(f"fly{r}", T, [(0, "opacity:0;" + at(*from_)), (t - 0.01, "opacity:0;" + at(*from_)),
                              (t, "opacity:1;" + at(*from_), BOTH), (t + 0.7, "opacity:1;" + at(*to)),
                              (t + 0.71, "opacity:0;" + at(*to)), (T, "opacity:0;" + at(*to))])
        s.anim(f"grow{r}", T, [(0, "transform:scaleX(0)"), (t + 0.7, "transform:scaleX(0)", "steps(7,end)"),
                               (t + 1.2, "transform:scaleX(1)"), (end, "transform:scaleX(1)"), (T, "transform:scaleX(0)")])
    out += s.label("suggestion", 550, 44) + s.box(550, 58, 164, 176, s.c["panel"], ink, 4)
    for r, b in enumerate([116, 96, 72]):
        out += s.group(s.rect(0, 0, b, 12, BANDS[r]), 574, 84 + r * 24, f"grow{r}")
        out += f'<g class="fly{r} moving">{s.rect(0, 0, 21, 21, BANDS[r])}</g>'
    s.show("press", T, 6.2, end)
    button = s.box(574, 174, 116, 42, s.c["paper"], ink, 3) + s.label("accept", 632, 201, ink, 20, "middle")
    out += button + s.group(s.rect(574, 174, 116, 42, BANDS[2]) + s.label("accept", 632, 201, "#1A1714", 20, "middle"), 0, 0, "press")
    s.anim("hand", T, [(0, at(700, 262)), (4.9, at(700, 262), BOTH), (5.9, at(656, 200)), (6.1, at(656, 200), "steps(1,end)"),
                       (6.2, at(653, 196), "steps(1,end)"), (6.4, at(656, 200)), (7.4, at(656, 200), BOTH), (8.4, at(700, 262)),
                       (T, at(700, 262))])
    return out + f'<g class="hand" style="{at(700, 262)}">{s.sprite("cursor", 0, 0, 3)}</g>'


def autos(s, T):
    ink, end = s.c["ink"], T - 0.4
    cable, out, front = 252, "", ""
    centres = [282, 462, 642]
    out += wire(s, f"M66 200V{cable}H{centres[2]}") + "".join(wire(s, f"M{c} {cable + 2}V186") for c in centres)
    for i in range(3):
        y = 72 + i * 44
        out += s.box(0, y, 132, 40, s.c["panel"], ink, 4) + s.rect(16, y + 17, 52, 6, s.c["marker"])
        for k in range(2):
            s.anim(f"led{i}{k}", 0.9 + 0.35 * i + 0.2 * k, [(0, "opacity:1"), (0.4, "opacity:.15"), (0.9 + 0.35 * i + 0.2 * k, "opacity:.15")], "step-end")
            out += s.rect(88 + k * 16, y + 15, 10, 10, BANDS[(i + k) % 3], f"led{i}{k}")
    for p, c in enumerate(centres):
        x, y, w, h = c - 75, 62, 150, 106
        out += screen(s, x, y, w, h)
        for k in range(5):
            colour = BANDS[4 - k]
            sq, t = packet(s, f"p{p}{k}", T, 0.5 + p * 0.35 + k * 0.75,
                           [(66, 206), (66, cable), (c, cable), (c, 178)], 420, colour)
            front += sq
            s.show(f"b{p}{k}", T, t, end)
            out += s.group(s.rect(x + 4, y + h - 4 - (k + 1) * 19.6, w - 8, 19.8, colour), 0, 0, f"b{p}{k}")
        s.show(f"r{p}", T, t + 0.7, end)
        done = s.rect(x + 4, y + 4, w - 8, h - 8, s.c["panel"]) + s.sprite("check", c - 27, y + 32, 6)
        out += s.group(done, 0, 0, f"r{p}")
    out += s.label("server", 66, 292, anchor="middle") + s.label("network", 200, 292, anchor="middle") + s.label("new PCs", 462, 292, anchor="middle")
    return out + front


def sovereign(s, T):
    ink, end = s.c["ink"], T - 0.4
    out = s.label("client's server", 172, 26)
    out += f'<rect x="172" y="40" width="430" height="226" fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="12 8"/>'
    out += s.label("internet", 716, 160, anchor="end")
    s.show("wall", T, 6.55, 7.05)
    s.anim("wall", T, [(0, "opacity:0"), (6.55, "opacity:1"), (6.75, "opacity:0"), (7.55, "opacity:1"), (7.7, "opacity:0"), (T, "opacity:0")], "step-end")
    out += f'<g class="wall moving">{s.rect(596, 40, 10, 226, BANDS[3])}</g>'
    # Person asking
    out += screen(s, 0, 100, 122, 92) + s.label("question", 61, 238, anchor="middle")
    s.anim("ask", T, [(0, "transform:scaleX(0)"), (0.2, "transform:scaleX(0)", "steps(6,end)"), (0.7, "transform:scaleX(1)"),
                      (end, "transform:scaleX(1)"), (T, "transform:scaleX(0)")])
    out += s.group(s.rect(0, 0, 60, 10, s.c["muted"]), 18, 120, "ask")
    # AI block
    out += wire(s, "M126 146H206") + wire(s, "M314 146H366")
    for i, c in enumerate(BANDS):
        s.anim(f"ai{i}", T, [(0, at()), (1.2 + i * 0.07, at(), "steps(2,end)"), (1.35 + i * 0.07, at(10 if i % 2 else -10), "steps(2,end)"),
                             (1.6 + i * 0.07, at()), (3.3 + i * 0.07, at(), "steps(2,end)"), (3.45 + i * 0.07, at(-10 if i % 2 else 10), "steps(2,end)"),
                             (3.7 + i * 0.07, at()), (T, at())])
        out += s.group(s.rect(210, 96 + i * 20, 100, 20.4, c), 0, 0, f"ai{i}")
    out += s.label("local AI", 260, 226, anchor="middle") + s.label("documents", 378, 250)
    front = packet(s, "q", T, 0.8, [(130, 146), (206, 146)], 190, BANDS[0])[0]
    # Documents
    found = {(1, 0): 0, (3, 1): 1, (0, 2): 2}
    for r in range(3):
        for c in range(4):
            x, y = 378 + c * 50, 62 + r * 56
            page = s.box(x, y, 36, 46, s.c["panel"], s.c["muted"], 3) + "".join(
                s.rect(x + 9, y + 11 + j * 9, 18 - 6 * (j == 2), 4, s.c["muted"]) for j in range(3))
            out += page
            if (c, r) in found:
                k = found[c, r]
                s.show(f"doc{k}", T, 1.9 + k * 0.3, end)
                out += s.group(s.rect(x, y, 36, 46, BANDS[k]) + "".join(s.rect(x + 9, y + 11 + j * 9, 18 - 6 * (j == 2), 4, "#1A1714") for j in range(3)), 0, 0, f"doc{k}")
                front += packet(s, f"d{k}", T, 2.6 + k * 0.2, [(x + 18, y + 23), (358, y + 23), (358, 146), (314, 146)], 330, BANDS[k])[0]
    front += packet(s, "a", T, 4.1, [(206, 146), (130, 146)], 190, BANDS[2])[0]
    for k, b in enumerate([84, 72, 50]):
        s.anim(f"ans{k}", T, [(0, "transform:scaleX(0)"), (4.6 + k * 0.4, "transform:scaleX(0)", "steps(8,end)"), (5 + k * 0.4, "transform:scaleX(1)"),
                              (end, "transform:scaleX(1)"), (T, "transform:scaleX(0)")])
        out += s.group(s.rect(0, 0, b, 10, BANDS[k]), 18, 138 + k * 15, f"ans{k}")
    # Nothing gets out: the ball meets the wall and comes back
    s.anim("bx", T, [(0, "opacity:0;" + at(516)), (5.99, "opacity:0;" + at(516)), (6, "opacity:1;" + at(516)), (6.55, "opacity:1;" + at(566)),
                     (7.1, "opacity:1;" + at(520)), (7.55, "opacity:1;" + at(566)), (8.5, "opacity:1;" + at(516)), (8.51, "opacity:0;" + at(516)), (T, "opacity:0;" + at(516))])
    s.anim("by", T, [(0, at(0, 150)), (6, at(0, 150), OUT_), (6.3, at(0, 96), IN), (6.55, at(0, 120), IN), (7.1, at(0, 230), OUT_),
                     (7.4, at(0, 160), IN), (7.55, at(0, 170), IN), (8, at(0, 230), OUT_), (8.25, at(0, 190), IN), (8.5, at(0, 230)), (T, at(0, 230))])
    return out + front + f'<g class="bx moving"><g class="by">{s.sprite("ball", 0, 0, 2)}</g></g>'


def relais(s, T):
    ink, end = s.c["ink"], T - 0.4
    out = wire(s, "M196 144H292") + wire(s, "M420 144H560") + wire(s, "M490 52V240") + wire(s, "M490 52H560") + wire(s, "M490 240H560")
    out += screen(s, 0, 78, 196, 128) + s.sprite("station", 292, 88, 4) + s.label("relais", 356, 216, anchor="middle")
    front, right = "", [10, 104, 198]
    for y in right:
        out += s.box(560, y, 156, 84, s.c["panel"], ink, 4)
    cmd = "ipconfig /all"
    # A command typed on the left reaches every screen at once
    text = s.label("> " + cmd, 18, 118, ink, 17)
    s.show("cmd", T, 0.3, end)
    s.anim("tp", T, [(0, at()), (0.4, at(), "steps(13,end)"), (1.5, at(13 * 10.2)), (T, at(13 * 10.2))])
    cover = s.clip(6, 98, 184, 28, s.group(s.rect(38, 98, 170, 28, s.c["panel"]) + s.rect(40, 103, 9, 18, BANDS[2]), 0, 0, "tp"))
    out += s.group(text + f'<g class="moving">{cover}</g>', 0, 0, "cmd")
    sq, t = packet(s, "go", T, 1.8, [(200, 144), (300, 144)], 330, BANDS[2], 18)
    front += sq
    t += 0.25
    for i, y in enumerate(right):
        path = [(416, 144), (490, 144), (490, y + 42), (556, y + 42)]
        length = sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(path, path[1:]))
        front += packet(s, f"o{i}", T, t, path, length / 0.6, BANDS[2], 18)[0]
        s.show(f"in{i}", T, t + 0.6, end)
        out += s.group(s.rect(574, y + 16, 6, 18, BANDS[2]) + s.label(cmd, 588, y + 31, ink, 15), 0, 0, f"in{i}")
    # A file dropped on the right goes back to everyone
    a = 4.2
    name = "report.pdf"
    for i, y in enumerate(right):
        when = a if i == 1 else a + 1.6
        s.show(f"f{i}", T, when, end)
        out += s.group(s.rect(574, y + 48, 14, 18, BANDS[0]) + s.label(name, 596, y + 63, ink, 15), 0, 0, f"f{i}")
    s.show("f3", T, a + 1.6, end)
    out += s.group(s.rect(18, 142, 18, 24, BANDS[0]) + s.label(name, 46, 161, ink, 17), 0, 0, "f3")
    front += packet(s, "back", T, a + 0.4, [(556, 144), (420, 144)], 340, BANDS[0], 18)[0]
    front += packet(s, "l", T, a + 1, [(296, 144), (200, 144)], 160, BANDS[0], 18)[0]
    for i in (0, 2):
        y = right[i]
        path = [(416, 144), (490, 144), (490, y + 42), (556, y + 42)]
        length = sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(path, path[1:]))
        front += packet(s, f"k{i}", T, a + 1, path, length / 0.6, BANDS[0], 18)[0]
    s.anim("hop", T, [(0, at()), (t - 0.25, at(), "steps(1,end)"), (t - 0.15, at(0, -4), "steps(1,end)"), (t, at()),
                      (a + 0.8, at(), "steps(1,end)"), (a + 0.9, at(0, -4), "steps(1,end)"), (a + 1, at()), (T, at())])
    return out + front


# Tools, on a station departure board

TOOLS = [("Development", ["Python", "TypeScript", "React", "FastAPI", "PHP", "C#"]),
         ("AI", ["Ollama", "RAG", "MCP servers", "machine learning"]),
         ("Infrastructure", ["Docker", "Proxmox", "Nginx", "Linux", "PXE", "Microsoft 365"]),
         ("3D", ["Blender", "Three.js"])]


def board(theme, mobile):
    T, rows = 16, []
    if mobile:
        cols, cw, ch, fs, x0, y0 = 26, 26, 46, 30, 22, 26
        for name, tools in TOOLS:
            rows.append((name, True))
            line = ""
            for tool in tools:
                if line and len(line) + 2 + len(tool) > cols:
                    rows.append((line, False))
                    line = ""
                line += ("  " if line else "") + tool
            rows.append((line, False))
        w = 720
    else:
        cols, cw, ch, fs, x0, y0 = 64, 19, 54, 25, 32, 30
        rows = [(name.ljust(15) + "  ".join(tools), None) for name, tools in TOOLS]
        w = 1280
    gap = 14 if not mobile else 4
    h = y0 * 2 + len(rows) * (ch + gap) - gap
    back, tile, split = ("#1A1714", "#2C2722", "#1A1714") if theme == "light" else ("#221D18", "#2F2923", "#221D18")
    s = Svg(w, h, theme, "Tools: " + "; ".join(f"{a}: {', '.join(b)}" for a, b in TOOLS))
    s.add(s.rect(0, 0, w, h, back))
    s.defs["tile"] = f'<pattern id="tile" width="{cw}" height="{ch}" patternUnits="userSpaceOnUse">{s.rect(1, 0, cw - 2, ch, tile)}</pattern>'
    flips, beat = 4, 0.09
    for k in range(flips):
        s.show(f"f{k}", T, k * beat, (k + 1) * beat)
    s.anim("z", T, [(0, "opacity:0"), (flips * beat, "opacity:1"), (T, "opacity:1")], "step-end")
    rnd = random.Random(27)
    letters = "ABCDEFGHJKLMNPRSTUVXYZ0123456789#/"
    s.css["cell"] = ".cell>*{animation-delay:var(--d)}"
    cells = []
    for r, (line, head) in enumerate(rows):
        y = y0 + r * (ch + gap)
        s.add(s.group(s.rect(0, 0, cols * cw, ch, "url(#tile)") + s.rect(0, ch / 2 - 1, cols * cw, 2, split), x0, y))
        for c, char in enumerate(line):
            if char == " ":
                continue
            # Glyphs share one scaled group, so a cell only holds its place and its letters
            place = f"translate({(x0 + c * cw + cw / 2) * 1000 / fs - 300:.0f} {(y + ch / 2 + fs * 0.35) * 1000 / fs:.0f})"
            faces = [(f"f{k} moving", rnd.choice(letters), BANDS[(k + 1) % 4]) for k in range(flips)]
            faces.append(("z", char, BANDS[0] if (head if mobile else c < 14) else "#FFF7EA"))
            for _, face, _ in faces:
                s.text(face, 0, 0, fs, "", "m5")
            uses = "".join(f'<use class="{cls}" href="#m5{ord(face)}" fill="{fill}"/>' for cls, face, fill in faces)
            delay = 0.2 + r * (0.12 if mobile else 0.3) + c * 0.035
            cells.append(f'<g class="cell" style="--d:{delay:.2f}s" transform="{place}">{uses}</g>')
    s.add(f'<g transform="scale({fs / 1000})">{"".join(cells)}</g>')
    return s


# Contact buttons

def button(theme, text, order):
    s = Svg(400, 116, theme, text)
    main = order == 0
    s.add(s.rect(0, 0, 400, 116, BANDS[2] if main else s.c["panel"]))
    s.add(s.text(text, 200, 66, 46, "#1A1714" if main else s.c["ink"], "a8", -0.02, "middle"))
    # Five squares run along the three buttons, one after the other
    T, a = 4.5, order * 0.9
    for i, colour in enumerate(BANDS):
        t = 0.1 + a + i * 0.09
        s.anim(f"r{i}", T, [(0, at(-20)), (t, at(-20)), (t + 1, at(404)), (T, at(404))])
        s.add(f'<g class="r{i} moving">{s.rect(0, 100, 16, 16, "#FFF7EA" if main and i == 2 else colour)}</g>')
    return s


def build():
    cards = [("cockpit", "XEFI support\ncockpit", "Internship at XEFI, Belgium", 10, cockpit, (15, 12, 9, 6, 3)),
             ("autos", "Autos", "Internship at XEFI, Belgium", 11, autos, (3, 6, 9, 12, 15)),
             ("sovereign-ai", "Sovereign AI", "Internship at VShift Solutions", 11, sovereign, (6, 13, 16, 11, 4)),
             ("relais", "Relais", "Open source, MIT licence", 9, relais, (14, 5, 10, 16, 8))]
    for theme in ("light", "dark"):
        for mobile in (False, True):
            end = f"{theme}{'-mobile' if mobile else ''}.svg"
            files = {"banner": banner(theme, mobile), "tools": board(theme, mobile)}
            for name, *rest in cards:
                files[name] = card(theme, mobile, *rest)
            for name, svg in files.items():
                print(name, end, svg.write(OUT / f"{name}-{end}") // 1000, "kB")
        for i, (name, text) in enumerate([("email", "Email"), ("site", "hdaugeron.fr"), ("linkedin", "LinkedIn")]):
            button(theme, text, i).write(OUT / f"{name}-{theme}.svg")


if __name__ == "__main__":
    build()
