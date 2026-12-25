"""Drawing kit for the animated SVGs of this profile: palette, pixel sprites, text and timelines.

GitHub only shows a README image as a plain <img>: no script and no web font can run in it.
Text is therefore drawn as outlines (glyphs.json) and every movement is a CSS animation inside the SVG.
"""
import json
from pathlib import Path

BANDS = ["#FFC21A", "#FF9A0E", "#FF6A13", "#E8331C", "#B8141C"]
THEMES = {
    "light": dict(paper="#FFF7EA", panel="#FBEBD2", line="#E8D6B8", marker="#D9C7A6", ink="#1A1714", muted="#5E544A"),
    "dark": dict(paper="#15120F", panel="#221D18", line="#3A322A", marker="#5E544A", ink="#FFF7EA", muted="#C9BBA8"),
}
GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text(encoding="utf-8"))
SPRITES = json.loads((Path(__file__).parent / "sprites.json").read_text(encoding="utf-8"))


def n(value):
    """Shortest text for a number."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def at(x=0, y=0):
    return f"transform:translate({n(x)}px,{n(y)}px)"


class Svg:
    def __init__(self, width, height, theme, title):
        self.w, self.h, self.c, self.title = width, height, THEMES[theme], title
        self.defs, self.css, self.body, self.clips = {}, {}, [], 0

    # Shapes

    def add(self, *parts):
        self.body.extend(parts)

    def rect(self, x, y, w, h, fill, cls="", extra=""):
        cls = f' class="{cls}"' if cls else ""
        return f'<rect{cls} x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"{extra}/>'

    def box(self, x, y, w, h, fill, stroke, width=3):
        """Filled rectangle with its outline kept inside."""
        i = width / 2
        return (f'<rect x="{n(x + i)}" y="{n(y + i)}" width="{n(w - width)}" height="{n(h - width)}" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def group(self, inner, x=0, y=0, cls="", style=""):
        """Placed at x, y; the class animates an inner group, so a movement never fights the position."""
        if cls or style:
            cls = f' class="{cls}"' if cls else ""
            style = f' style="{style}"' if style else ""
            inner = f"<g{cls}{style}>{inner}</g>"
        return f'<g transform="translate({n(x)} {n(y)})">{inner}</g>' if x or y else inner

    def clip(self, x, y, w, h, inner, cls=""):
        self.clips += 1
        key = f"c{self.clips}"
        self.defs[key] = f'<clipPath id="{key}">{self.rect(x, y, w, h, "#000", cls)}</clipPath>'
        return f'<g clip-path="url(#{key})">{inner}</g>'

    def text_width(self, text, size, font="a8", spacing=0.0):
        return sum(GLYPHS[font][ch][0] + spacing * 1000 for ch in text) * size / 1000

    def text(self, text, x, y, size, fill, font="a8", spacing=0.0, anchor="start"):
        shift = {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.text_width(text, size, font, spacing)
        pen, out = 0, []
        for ch in text:
            advance, outline = GLYPHS[font][ch]
            if outline:
                key = f"{font}{ord(ch)}"
                self.defs[key] = f'<path id="{key}" d="{outline}"/>'
                out.append(f'<use href="#{key}" x="{n(pen)}"/>' if pen else f'<use href="#{key}"/>')
            pen += advance + spacing * 1000
        return f'<g fill="{fill}" transform="translate({n(x - shift)} {n(y)}) scale({size / 1000:.4g})">{"".join(out)}</g>'

    def label(self, text, x, y, fill=None, size=20, anchor="start"):
        return self.text(text, x, y, size, fill or self.c["muted"], "m5", 0, anchor)

    def sprite(self, name, x=0, y=0, scale=3):
        """Pixel drawing, one path per colour."""
        key = f"s-{name}"
        if key not in self.defs:
            paths = {}
            for row, line in enumerate(SPRITES["drawings"][name]):
                col = 0
                while col < len(line):
                    end = col
                    while end < len(line) and line[end] == line[col]:
                        end += 1
                    if line[col] != ".":
                        paths.setdefault(line[col], []).append(f"M{col} {row}h{end - col}v1h-{end - col}z")
                    col = end
            inner = "".join(f'<path fill="{SPRITES["palette"][k]}" d="{"".join(d)}"/>' for k, d in paths.items())
            self.defs[key] = f'<g id="{key}" shape-rendering="crispEdges">{inner}</g>'
        return f'<use href="#{key}" transform="translate({n(x)} {n(y)}) scale({n(scale)})"/>'

    # Movement

    def anim(self, cls, seconds, steps, ease="linear", loop=True, delay=0.0):
        """steps: [(second, "css"), (second, "css", "easing until the next step"), ...]"""
        frames = {}
        for step in steps:
            percent = n(100 * step[0] / seconds)
            css = step[1] + (f";animation-timing-function:{step[2]}" if len(step) > 2 else "")
            frames.setdefault(css, []).append(f"{percent}%")
        keyframes = "".join(f'{",".join(k)}{{{css}}}' for css, k in frames.items())
        count = "infinite" if loop else "1"
        self.css[cls] = (f"@keyframes {cls}{{{keyframes}}}"
                         f".{cls}{{animation:{cls} {n(seconds)}s {ease} {n(delay)}s {count} both}}")
        return cls

    def show(self, cls, seconds, start, end, loop=True):
        """Visible from start to end, without a fade. Drawn as visible when motion is reduced."""
        steps = [(0, "opacity:0")] if start > 0 else []
        steps += [(start, "opacity:1"), (end, "opacity:1" if end >= seconds else "opacity:0")]
        if end < seconds:
            steps.append((seconds, "opacity:0"))
        return self.anim(cls, seconds, steps, "step-end", loop)

    def write(self, path):
        still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.moving{display:none}}"
        text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img">'
                f"<title>{self.title}</title><style>{''.join(self.css.values())}{still}</style>"
                f"<defs>{''.join(self.defs.values())}</defs>{''.join(self.body)}</svg>\n")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(text, encoding="utf-8")
        return len(text)
