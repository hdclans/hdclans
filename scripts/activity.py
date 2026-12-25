"""Draws the contributions of the last 12 months, week by week.

Run by .github/workflows/activity.yml every day. Locally: GITHUB_TOKEN=... python3 scripts/activity.py
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from kit import BANDS, Svg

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


def chart(theme, mobile, total, weeks):
    w, h, left, col = (720, 540, 84, 11) if mobile else (1280, 460, 112, 21)
    ground, height, margin, small = h - 60, 300 if mobile else 250, 32 if mobile else 48, 22 if mobile else 20
    s = Svg(w, h, theme, f"{total:,} contributions in the last 12 months, per week")
    s.add(s.rect(0, 0, w, h, s.c["paper"]))
    s.add(s.text(f"{total:,} contributions", margin, 66 if mobile else 78, 46, s.c["ink"], "a8", -0.025))
    lines = ["Commits, pull requests and issues per week,", "over the last 12 months"]
    for i, line in enumerate(lines if mobile else [" ".join(lines)]):
        s.add(s.label(line, margin, (104 if mobile else 116) + i * 30, size=22))

    # Scale: five round steps, one colour each
    best = max(count for _, count in weeks)
    step = next(k * 10 ** p // 10 for p in range(1, 7) for k in (10, 15, 20, 30, 50) if k * 10 ** p // 10 * 5 >= best)
    end = left + col * len(weeks)
    for k in range(6):
        y = ground - height * k / 5
        s.add(s.rect(left, y - 0.75, end - left, 1.5, s.c["marker" if k == 0 else "line"]))
        s.add(s.label(f"{k * step:,}", left - 14, y + small * 0.36, size=small, anchor="end"))

    for i, (day, count) in enumerate(weeks):
        x = left + i * col
        for k, colour in enumerate(reversed(BANDS)):
            part = min(count, (k + 1) * step) - k * step
            if part > 0:
                tall = part / step * height / 5
                s.add(s.rect(x + 1, ground - k * height / 5 - tall, col - 2, tall, colour))
        if count == best:
            s.add(s.text(f"{count:,}", x + col / 2, ground - count / step * height / 5 - 10, small + 2, s.c["ink"], "a8", 0, "middle"))
        month = date.fromisoformat(day)
        if month.day <= 7 and i < len(weeks) - 2 and (month.month % 2 or not mobile):
            s.add(s.rect(x, ground, 2, 8, s.c["marker"]), s.label(month.strftime("%b"), x, ground + 34, size=small))
    return s


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "output")
    total, weeks = fetch(os.environ.get("LOGIN", "hdclans"), os.environ["GITHUB_TOKEN"])
    for theme in ("light", "dark"):
        for mobile in (False, True):
            name = f"activity-{theme}{'-mobile' if mobile else ''}.svg"
            print(name, chart(theme, mobile, total, weeks).write(out / name) // 1000, "kB")
