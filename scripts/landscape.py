"""Draws the last year of contributions as a landscape that a ball paints week after week.

Run by .github/workflows/landscape.yml every day. Locally: GITHUB_TOKEN=... python3 scripts/landscape.py
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from kit import BANDS, Svg, at
from scenes import IN, OUT_

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date contributionCount } } } } } }"""


def fetch(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request("https://api.github.com/graphql", body, {"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        data = json.load(answer)
    if data.get("errors"):
        sys.exit(f"GitHub refused the query: {data['errors']}")
    calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [(week["contributionDays"][0]["date"], sum(day["contributionCount"] for day in week["contributionDays"]))
             for week in calendar["weeks"]]
    return calendar["totalContributions"], weeks


def landscape(theme, mobile, total, weeks):
    w, h, left, col = (720, 500, 24, 11) if mobile else (1280, 430, 48, 20)
    ground, peak, ball = h - 62, 230 if mobile else 220, 32
    s = Svg(w, h, theme, f"{total:,} contributions in the last year, one column per week")
    s.add(s.rect(0, 0, w, h, s.c["paper"]))
    s.add(s.text(f"{total:,} contributions", left, 66 if mobile else 78, 46, s.c["ink"], "a8", -0.025))
    s.add(s.label("in the last year, one column per week", left, 104 if mobile else 116, size=22))

    top_week = max(count for _, count in weeks) or 1
    pixel = 5
    heights = [max(pixel, round(count / top_week * peak / pixel) * pixel) if count else 0 for _, count in weeks]
    xs = [left + i * col for i in range(len(weeks))]
    end = xs[-1] + col

    # Bare landscape, then each week in colour, cut in five layers from the ground up
    bare = "".join(f"M{x} {ground}v-{height}h{col}v{height}z" for x, height in zip(xs, heights) if height)
    s.add(f'<path fill="{s.c["line"]}" d="{bare}" shape-rendering="crispEdges"/>')
    layer = peak / 5
    for i, (x, height) in enumerate(zip(xs, heights)):
        parts = [(colour, k * layer, min(height, (k + 1) * layer) - k * layer) for k, colour in enumerate(reversed(BANDS))]
        paint = "".join(s.rect(x, ground - low - part, col, part, colour) for colour, low, part in parts if part > 0)
        if paint:
            s.add(f'<g class="w{i}" shape-rendering="crispEdges">{paint}</g>')

    # Path of the ball: one hop per week, quicker over the flat parts, then into the waiting cart
    begin, times = 0.5, [0.5]
    for here, there in zip(heights, heights[1:] + [peak]):
        times.append(times[-1] + (0.17 if max(here, there) <= 20 else 0.33))
    finish = times[-1]
    loop = round(finish + 3.6, 1)
    cart = end + (8 if mobile else 30)
    scale = 2 if mobile else 3
    rail = ground + 2
    tops = [ground - height - ball for height in heights]
    places = [(x + col / 2 - ball / 2, y) for x, y in zip(xs, tops)] + [(cart + 12 * scale - ball / 2, rail - 16 * scale - 12)]
    across, down = [(0, at(-60)), (begin, at(places[0][0]))], [(0, at(0, places[0][1] - 90), IN), (begin, at(0, places[0][1]), OUT_)]
    for i in range(len(weeks)):
        t, hop, (x, y), (nx, ny) = times[i], times[i + 1] - times[i], places[i], places[i + 1]
        across.append((t + hop, at(nx)))
        # The higher the climb, the longer the ball rises
        crest = min(y, ny) - (16 if hop < 0.2 else 30)
        rise = hop * (y - crest) ** 0.5 / ((y - crest) ** 0.5 + (ny - crest) ** 0.5)
        down += [(t + rise, at(0, crest), IN), (t + hop, at(0, ny), OUT_)]
        s.anim(f"w{i}", loop, [(0, "opacity:0"), (t, "opacity:1"), (loop - 0.4, "opacity:0"), (loop, "opacity:0")], "step-end")
    down.pop()
    leave, out = finish + 0.5, w + 40
    down += [(finish, at(0, places[-1][1])), (loop, at(0, places[-1][1]))]
    across += [(leave, at(places[-1][0]), IN), (leave + 1.6, at(places[-1][0] + out - cart)), (loop, at(places[-1][0] + out - cart))]
    s.anim("bx", loop, across)
    s.anim("by", loop, down)
    s.anim("ride", loop, [(0, at(out)), (2, at(out), OUT_), (4, at(cart)), (leave, at(cart), IN), (leave + 1.6, at(out)), (loop, at(out))])
    s.anim("turn", 0.24, [(0, "opacity:0"), (0.12, "opacity:1"), (0.24, "opacity:1")], "step-end")
    s.anim("roll", loop, [(0, "opacity:0"), (2, "opacity:1"), (3.6, "opacity:0"), (leave, "opacity:1"), (loop, "opacity:1")], "step-end")

    # Ground, track and months
    s.add(s.rect(0, ground, w, 2, s.c["marker"]))
    s.defs["track"] = f'<pattern id="track" width="{8 * scale}" height="{6 * scale}" patternUnits="userSpaceOnUse">{s.sprite("rail", 0, 0, scale)}</pattern>'
    s.add(s.group(s.rect(0, 0, w - end, 6 * scale, "url(#track)"), end + 4, ground - 1))
    for i, (day, _) in enumerate(weeks):
        month = date.fromisoformat(day)
        first = month.day <= 7 and i < len(weeks) - 2
        if first and (month.month % 2 or not mobile):
            s.add(s.rect(xs[i], ground + 2, 2, 8, s.c["marker"]), s.label(month.strftime("%b"), xs[i], ground + 34, size=20 if mobile else 18))
    s.add(f'<g class="bx" style="{at(places[-1][0])}"><g class="by" style="{at(0, places[-1][1])}">{s.sprite("ball", 0, 0, 2)}</g></g>')
    wheels = f'<g class="roll moving"><g class="turn">{s.sprite("wheel", 3 * scale, 12 * scale, scale)}{s.sprite("wheel", 15 * scale, 12 * scale, scale)}</g></g>'
    s.add(f'<g class="ride" style="{at(cart)}">{s.group(s.sprite("cart", 0, 0, scale) + wheels, 0, rail - 16 * scale)}</g>')
    return s


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "output")
    total, weeks = fetch(os.environ.get("LOGIN", "hdclans"), os.environ["GITHUB_TOKEN"])
    for theme in ("light", "dark"):
        for mobile in (False, True):
            name = f"landscape-{theme}{'-mobile' if mobile else ''}.svg"
            print(name, landscape(theme, mobile, total, weeks).write(out / name) // 1000, "kB")
