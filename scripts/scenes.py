"""Draws the images of the profile README into assets/. Run: python3 scripts/scenes.py"""
from pathlib import Path

from kit import BANDS, Svg, at

OUT = Path(__file__).parent.parent / "assets"
# Monogram, one outline per colour band, each overlapping the next one a little (380 x 390)
MONOGRAM = [
    "M0 0H110V79.5H0ZM240.6 0C259.1 0 277.4 5.2 294.5 15.1C311.5 25.1 326.9 39.7 339.7 57.9C344.5 64.7 348.9 71.9"
    " 352.9 79.5H190V0Z",
    "M0 78H110V140H190V157.5H0V78ZM264 157.5C261.2 149.3 257.5 141.8 253 135.2C247.6 127.3 241.2 121 234 116.6C22"
    "6.8 112.3 219.1 110 211.3 110H190V78H352.1C359.2 91.3 365.1 105.8 369.6 121.1C373.1 132.9 375.7 145.1 377.4 "
    "157.5H264Z",
    "M0 156H190V235.5H0V156ZM262.9 235.5C263.9 232.8 264.8 230 265.6 227.2C268.5 217 270 206 270 195C270 184 268."
    "5 173 265.6 162.8C265 160.5 264.2 158.2 263.5 156H377.2C379.1 168.8 380 181.9 380 195C380 208.6 379 222.2 37"
    "7 235.5H262.9Z",
    "M0 234H190V250H110V313.5H0V234ZM190 313.5V280H211.3C219.1 280 226.8 277.7 234 273.4C241.2 269 247.6 262.7 25"
    "3 254.8C257.2 248.6 260.7 241.6 263.5 234H377.2C375.4 245.9 372.9 257.6 369.6 268.9C364.9 284.8 358.8 299.8 "
    "351.3 313.5H190Z",
    "M0 312H110V390H0V312ZM190 390V312H352.1C348.3 319.1 344.2 325.8 339.7 332.1C326.9 350.3 311.5 364.9 294.5 37"
    "4.9C277.4 384.8 259.1 390 240.6 390H190Z",
]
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
        s.anim(f"name{i}", 0.5, [(0, "opacity:0;" + at(0, 24)), (0.5, "opacity:1;" + at())], OUT_, False, 0.25 + i * 0.12)
        s.add(s.group(s.text(word, left, top + i * 98, size, s.c["ink"], "a8", -0.035), 0, 0, f"name{i}"))

    # Monogram: its five bands arrive one by one, then are shaken when the ball flies past
    ride = 14
    bands = ""
    for i, (colour, outline) in enumerate(zip(BANDS, MONOGRAM)):
        side = 60 if i % 2 else -60
        s.anim(f"in{i}", 0.4, [(0, "opacity:0;" + at(side)), (0.4, "opacity:1;" + at())], "steps(5,end)", False, 0.5 + i * 0.12)
        hit = 5.9 - i * 0.07
        s.anim(f"push{i}", ride, [(0, at()), (hit, at(), "steps(3,end)"), (hit + 0.16, at(side * 0.75), "steps(5,end)"),
                                  (hit + 0.75, at()), (ride, at())])
        bands += s.group(s.group(f'<path fill="{colour}" d="{outline}"/>', 0, 0, f"push{i}"), 0, 0, f"in{i}")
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


# Project cards: a title and a still 720 x 300 diagram

def card(theme, mobile, title, where, diagram, steps):
    w, h = (720, 470) if mobile else (1280, 340)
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
    s.add(f'<g transform="{place}">{diagram(s)}</g>')
    return s


def screen(s, x, y, w, h):
    foot = s.rect(x + w / 2 - 10, y + h, 20, 10, s.c["ink"]) + s.rect(x + w / 2 - 30, y + h + 10, 60, 6, s.c["ink"])
    return foot + s.box(x, y, w, h, s.c["panel"], s.c["ink"], 4)


def wire(s, d):
    return f'<path d="{d}" fill="none" stroke="{s.c["marker"]}" stroke-width="4"/>'


def packet(s, x, y, colour):
    return s.rect(x - 8, y - 8, 16, 16, colour)


def cockpit(s):
    """A ticket, what the AI found for it, its suggestion, and the technician who accepts."""
    ink = s.c["ink"]
    out = "".join(wire(s, f"M150 150H186V{y}H214") for y in (52, 150, 248))
    out += s.label("ticket", 0, 78) + s.box(0, 92, 150, 116, s.c["panel"], ink, 4)
    out += "".join(s.rect(20, 116 + i * 24, b, 10, s.c["muted"]) for i, b in enumerate([108, 84, 56]))
    out += s.sprite("check", 102, 168, 4)
    for r, (name, hit) in enumerate([("tickets", 6), ("past interventions", 3), ("client records", 8)]):
        y = 42 + r * 98
        out += s.label(name, 220, y - 14)
        out += "".join(s.rect(220 + i * 27, y, 21, 21, BANDS[r] if i == hit else s.c["line"]) for i in range(10))
    out += s.label("suggestion", 550, 44) + s.box(550, 58, 164, 176, s.c["panel"], ink, 4)
    out += "".join(s.rect(574, 84 + r * 24, b, 12, BANDS[r]) for r, b in enumerate([116, 96, 72]))
    out += s.rect(574, 174, 116, 42, BANDS[2]) + s.label("accept", 632, 201, "#1A1714", 20, "middle")
    return out + s.sprite("cursor", 672, 204, 3)


def autos(s):
    """A server and three new PCs, at three moments of their installation."""
    ink, cable, centres = s.c["ink"], 252, [282, 462, 642]
    out = wire(s, f"M66 200V{cable}H{centres[2]}") + "".join(wire(s, f"M{c} {cable + 2}V186") for c in centres)
    for i in range(3):
        y = 72 + i * 44
        out += s.box(0, y, 132, 40, s.c["panel"], ink, 4) + s.rect(16, y + 17, 52, 6, s.c["marker"])
        out += "".join(s.rect(88 + k * 16, y + 15, 10, 10, BANDS[(i + k) % 3]) for k in range(2))
    for c, layers in zip(centres, (5, 3, 1)):
        out += screen(s, c - 75, 62, 150, 106)
        if layers == 5:
            out += s.sprite("check", c - 27, 94, 6)
        else:
            out += "".join(s.rect(c - 71, 164 - (k + 1) * 19.6, 142, 19.8, BANDS[4 - k]) for k in range(layers))
    for x, colour in ((130, BANDS[1]), (232, BANDS[3]), (372, BANDS[1]), (552, BANDS[3])):
        out += packet(s, x, cable, colour)
    return out + s.label("server", 66, 292, anchor="middle") + s.label("network", 200, 292, anchor="middle") + s.label("new PCs", 462, 292, anchor="middle")


def sovereign(s):
    """The question, the AI and the documents: everything but the reader stays inside the client's server."""
    ink = s.c["ink"]
    out = s.label("client's server", 172, 26) + s.label("internet", 716, 160, anchor="end")
    out += f'<rect x="172" y="40" width="430" height="226" fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="12 8"/>'
    out += screen(s, 0, 100, 122, 92) + s.label("question", 61, 238, anchor="middle") + s.rect(18, 120, 60, 10, s.c["muted"])
    out += "".join(s.rect(18, 138 + k * 15, b, 10, BANDS[k]) for k, b in enumerate([84, 72, 50]))
    out += wire(s, "M126 146H206") + wire(s, "M314 146H366") + packet(s, 150, 146, BANDS[2]) + packet(s, 340, 146, BANDS[0])
    out += "".join(s.rect(210, 96 + i * 20, 100, 20.4, c) for i, c in enumerate(BANDS))
    out += s.label("local AI", 260, 226, anchor="middle") + s.label("documents", 378, 250)
    found = {(1, 0): 0, (3, 1): 1, (0, 2): 2}
    for r in range(3):
        for c in range(4):
            x, y, hit = 378 + c * 50, 62 + r * 56, found.get((c, r))
            line = s.c["muted"] if hit is None else "#1A1714"
            out += s.box(x, y, 36, 46, s.c["panel"], line, 3) if hit is None else s.rect(x, y, 36, 46, BANDS[hit])
            out += "".join(s.rect(x + 9, y + 11 + j * 9, 18 - 6 * (j == 2), 4, line) for j in range(3))
    return out


def relais(s):
    """A command and a file, sent once, present on every screen."""
    ink = s.c["ink"]
    out = wire(s, "M196 144H292") + wire(s, "M420 144H560") + wire(s, "M490 52V240") + wire(s, "M490 52H560") + wire(s, "M490 240H560")
    out += screen(s, 0, 78, 196, 128) + s.sprite("station", 292, 88, 4) + s.label("relais", 356, 216, anchor="middle")
    out += s.label("> ipconfig /all", 18, 118, ink, 17) + s.rect(18, 142, 18, 24, BANDS[0]) + s.label("report.pdf", 46, 161, ink, 17)
    out += packet(s, 244, 144, BANDS[2])
    for y in (10, 104, 198):
        out += s.box(560, y, 156, 84, s.c["panel"], ink, 4) + packet(s, 526, y + 42 - 2 * (y == 104), BANDS[2])
        out += s.rect(574, y + 16, 6, 18, BANDS[2]) + s.label("ipconfig /all", 588, y + 31, ink, 15)
        out += s.rect(574, y + 48, 14, 18, BANDS[0]) + s.label("report.pdf", 596, y + 63, ink, 15)
    return out


# Tools: four short lists

TOOLS = [("Development", ["Python", "TypeScript", "React", "FastAPI", "PHP", "C#"]),
         ("AI", ["Ollama", "RAG", "MCP servers", "Machine learning"]),
         ("Infrastructure", ["Docker", "Proxmox", "Nginx", "Linux", "PXE", "Microsoft 365"]),
         ("3D", ["Blender", "Three.js"])]


def tools(theme, mobile):
    w, h, columns, wide, head, size, row = (720, 836, 2, 316, 42, 35, 48) if mobile else (1280, 408, 4, 272, 36, 29, 42)
    s = Svg(w, h, theme, "Tools: " + "; ".join(f"{a}: {', '.join(b)}" for a, b in TOOLS))
    s.add(s.rect(0, 0, w, h, s.c["paper"]))
    left, gap = (32, 24) if mobile else (48, 32)
    for i, (name, items) in enumerate(TOOLS):
        x, y = left + (i % columns) * (wide + gap), 40 + (i // columns) * 398
        s.add(s.rect(x, y, wide, 12, BANDS[i]), s.text(name, x, y + 60, head, s.c["ink"], "a8", -0.02))
        for k, item in enumerate(items):
            s.add(s.text(item, x, y + 60 + (k + 1) * row + 4, size, s.c["ink"], "a6"))
    return s


# Contact buttons

def button(theme, text, order):
    s = Svg(400, 116, theme, text)
    s.add(s.rect(0, 0, 400, 116, s.c["panel"]), s.text(text, 200, 66, 46, s.c["ink"], "a8", -0.02, "middle"))
    # Five squares run along the three buttons, one after the other
    T, a = 4.5, order * 0.9
    for i, colour in enumerate(BANDS):
        t = 0.1 + a + i * 0.09
        s.anim(f"r{i}", T, [(0, at(-20)), (t, at(-20)), (t + 1, at(404)), (T, at(404))])
        s.add(f'<g class="r{i} moving">{s.rect(0, 100, 16, 16, colour)}</g>')
    return s


def build():
    cards = [("cockpit", "XEFI support\ncockpit", "Internship at XEFI, Belgium", cockpit, (15, 12, 9, 6, 3)),
             ("autos", "Autos", "Internship at XEFI, Belgium", autos, (3, 6, 9, 12, 15)),
             ("sovereign-ai", "Sovereign AI", "Internship at VShift Solutions", sovereign, (6, 13, 16, 11, 4)),
             ("relais", "Relais", "Open source, MIT licence", relais, (14, 5, 10, 16, 8))]
    for theme in ("light", "dark"):
        for mobile in (False, True):
            end = f"{theme}{'-mobile' if mobile else ''}.svg"
            files = {"banner": banner(theme, mobile), "tools": tools(theme, mobile)}
            for name, *rest in cards:
                files[name] = card(theme, mobile, *rest)
            for name, svg in files.items():
                print(name, end, svg.write(OUT / f"{name}-{end}") // 1000, "kB")
        for i, (name, text) in enumerate([("email", "Email"), ("site", "hdaugeron.fr"), ("linkedin", "LinkedIn")]):
            button(theme, text, i).write(OUT / f"{name}-{theme}.svg")


if __name__ == "__main__":
    build()
