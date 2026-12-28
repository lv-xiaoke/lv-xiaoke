"""Render the public GitHub calendar. Run with python scripts/activity.py."""

import math
import os
import re
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen
from xml.etree import ElementTree


SOURCE = "https://github.com/users/lv-xiaoke/contributions"
TARGET = Path(__file__).resolve().parents[1] / "assets" / "activity.svg"
COLORS = ("#242d38", "#11543e", "#138354", "#1aaf68", "#45dd8b")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
STEP = 20


class Calendar(HTMLParser):
    """GitHub serves days in weekday order. Keep dates, never server markup."""

    def __init__(self):
        super().__init__()
        self.days = {}
        self.heading = ""
        self.in_heading = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h2" and attrs.get("id") == "js-contribution-activity-description":
            self.in_heading = True
        if tag == "td" and "data-date" in attrs:
            day = date.fromisoformat(attrs["data-date"])
            level = int(attrs.get("data-level", "-1"))
            if day in self.days or level not in range(len(COLORS)):
                raise ValueError(f"Invalid contribution cell for {day}")
            self.days[day] = level

    def handle_data(self, data):
        if self.in_heading:
            self.heading += data

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_heading = False

    def validate(self, today):
        days = sorted(self.days)
        if not 365 <= len(days) <= 373 or days[0].weekday() != 6:
            raise ValueError("Expected a full GitHub calendar starting on Sunday")
        if (days[-1] - days[0]).days != len(days) - 1 or abs((today - days[-1]).days) > 1:
            raise ValueError("Calendar has gaps or is stale")
        match = re.search(r"([\d,]+)\s+contributions?\b", self.heading)
        if not match:
            raise ValueError("Missing annual contribution count")
        total = int(match[1].replace(",", ""))
        active = sum(level != 0 for level in self.days.values())
        if total < active or bool(total) != bool(active):
            raise ValueError("Contribution count disagrees with calendar")
        return days, total


def snake(columns):
    # All segments follow one path with a one-cell delay. Explicit transforms
    # provide the same pose in static renderers and reduced-motion mode.
    route = [(24 + STEP * x, 136 + STEP * round(1.85 * math.sin(0.42 * x)))
             for x in range(-2, columns + 3)]
    frames = "".join(f"{100*i/(len(route)-1):.4f}%{{transform:translate({x}px,{y}px)}}"
                     for i, (x, y) in enumerate(route))
    tick = 0.22
    parts = [
        f'<style>@keyframes crawl{{{frames}}}'
        f'.segment{{animation:crawl {(len(route)-1)*tick:.2f}s steps(4,end) infinite}}'
        '@media (prefers-reduced-motion:reduce){.segment{animation:none}}</style>',
        f'<clipPath id="grid"><rect x="16" y="68" width="{STEP*columns-4}" height="136"/></clipPath>',
        '<g clip-path="url(#grid)">',
    ]
    shades = ["#b9ffe1", "#97ffce", "#80fac2", "#6cf2b8", "#5dedb0",
              "#4de1a4", "#43d598", "#38c58f", "#32b385", "#31a27d", "#308e72"]
    for i in reversed(range(len(shades))):
        index = len(route) // 2 + 4 - i
        x, y = route[index]
        parts.append(f'<g class="segment" transform="translate({x} {y})" '
                     f'style="animation-delay:-{index*tick:.2f}s" fill="{shades[i]}">')
        if i:
            r = 8 - max(0, i - 6)
            parts.append(f'<rect x="{-r}" y="{-r}" width="{2*r}" height="{2*r}" rx="3"/>')
        else:
            parts.extend([
                '<path fill="#ff839a" d="M10 -1h8v-3h4v3h-3v2h3v3h-4V1h-8z"/>',
                '<path d="M-10 -7h3v-3H8v3h4V7H8v3H-7V7h-3z"/>',
                '<path fill="#092621" d="M3 -7h4v4H3zM3 3h4v4H3z"/>',
            ])
        parts.append('</g>')
    return "".join(parts) + '</g>'


def render(calendar, today):
    days, total = calendar.validate(today)
    columns = (len(days) + 6) // 7
    width = columns * STEP + 28
    label = f"{total:,} contribution{'s' if total != 1 else ''} in the last year"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="220" '
        f'viewBox="0 0 {width} 220" role="img" aria-labelledby="title desc">',
        f'<title id="title">lv-xiaoke · GitHub activity · {label}</title>',
        f'<desc id="desc">Public GitHub calendar from {days[0]} to {days[-1]}. '
        'Brighter green indicates more contributions. A mint snake crosses the grid.</desc>',
        f'<rect width="{width}" height="220" rx="16" fill="#10161f"/>',
        '<g font-family="Segoe UI,Arial,sans-serif" font-size="14" fill="#a0afc1">',
        '<path fill="none" stroke="#79f3bd" stroke-width="3" '
        'd="M16 25h6l4 -9 6 17 4 -8h6"/>',
        '<text x="52" y="31" font-size="19" font-weight="bold" fill="#edf5ff">GitHub activity</text>',
        f'<text x="208" y="30" font-size="16">{label}</text>',
        f'<text x="{width-208}" y="30">Less</text><text x="{width-54}" y="30">More</text>',
    ]
    cells = [[] for _ in COLORS]
    for i, day in enumerate(days):
        col, row = divmod(i, 7)
        x, y = 16 + STEP * col, 68 + STEP * row
        if day.day == 1 and col <= columns - 2:
            parts.append(f'<text x="{x}" y="57">{MONTHS[day.month-1]}</text>')
        cells[calendar.days[day]].append(f"M{x} {y}h16v16h-16z")
    parts.append('</g>')
    for i, color in enumerate(COLORS):
        parts.append(f'<rect x="{width-168+i*22}" y="17" width="16" height="16" rx="3" fill="{color}"/>')
        if cells[i]:
            parts.append(f'<path fill="{color}" d="{"".join(cells[i])}"/>')
    parts.extend([snake(columns), '</svg>\n'])
    return "\n".join(parts)


def main():
    # Anonymous request, including on Actions. No private API or token.
    request = Request(SOURCE, headers={"Accept": "text/html", "Accept-Language": "en-US",
                                       "User-Agent": "lv-xiaoke-profile-calendar"})
    calendar = Calendar()
    with urlopen(request, timeout=25) as response:
        calendar.feed(response.read(2_000_000).decode("utf-8"))
    calendar.close()
    svg = render(calendar, datetime.now(timezone.utc).date())
    ElementTree.fromstring(svg)
    TARGET.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=TARGET.parent, delete=False) as temp:
        temp.write(svg.encode("utf-8"))
    try:
        os.replace(temp.name, TARGET)
    finally:
        Path(temp.name).unlink(missing_ok=True)
    print(f"Rendered {len(calendar.days)} public calendar days to {TARGET.name}")


if __name__ == "__main__":
    main()
