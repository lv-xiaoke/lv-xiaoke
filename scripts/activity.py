"""Render a year of combined commit totals without publishing repository data."""

import csv
import json
import math
import re
import subprocess
from base64 import b64encode
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs"
SCENE = ROOT / "assets" / "starfall.webp"
SNAPSHOT = Path(__file__).with_name("activity-snapshot.json")
DAY = timedelta(days=1)
PUBLIC_QUERY = """query($who:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$who) {
    contributionsCollection(from:$from, to:$to) {
      commitContributionsByRepository(maxRepositories:100) {
        repository { isPrivate }
        contributions(first:100) {
          pageInfo { hasNextPage }
          nodes { occurredAt commitCount }
        }
      }
    }
  }
}"""
GEMS = [
    ("#0b7e9b", "#42cae0", "#bcfaff"),
    ("#108977", "#1de9bd", "#aeffe0"),
    ("#7847d4", "#ae79ff", "#f0dcff"),
    ("#e57430", "#ffb540", "#fff7ae"),
]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
STEP = 20


def public_commits(start, end):
    """Query only public commit contributions. Never publish API responses."""
    result = subprocess.run([
        "gh", "api", "graphql", "-f", "query=" + PUBLIC_QUERY,
        "-f", "who=lv-xiaoke", "-f", f"from={start}T00:00:00Z", "-f", f"to={end}T23:59:59Z",
    ], capture_output=True, check=True)
    payload = json.loads(result.stdout)
    if payload.get("errors"):
        raise ValueError("GitHub returned a partial response")
    repos = payload["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]
    if len(repos) >= 100:
        raise ValueError("Too many repositories. Shorten the requested interval.")
    counts = Counter()
    for repo in repos:
        if repo["repository"]["isPrivate"]:
            continue
        contributions = repo["contributions"]
        if contributions["pageInfo"]["hasNextPage"]:
            raise ValueError("Incomplete commit history")
        for entry in contributions["nodes"]:
            day = date.fromisoformat(entry["occurredAt"][:10])
            count = entry["commitCount"]
            if not start <= day <= end or type(count) is not int or count < 0:
                raise ValueError("Invalid commit record")
            counts[day] += count
    return counts


def read_counts(today, source=SNAPSHOT):
    """Use a pooled daily baseline, then refresh new public commits in UTC.

    Each baseline date is already aggregated across accounts and repositories.
    The last day is partial, so only add the change in that day's public count.
    """
    data = json.loads(source.read_text(encoding="utf-8"))
    cutoff = date.fromisoformat(data["through"])
    baseline = {date.fromisoformat(day): n for day, n in data["daily"].items()}
    known_public = data["public_on_last_day"]
    if (cutoff > today or max(baseline) > cutoff
            or any(type(n) is not int or n < 0 for n in baseline.values())
            or not 0 <= known_public <= baseline.get(cutoff, 0)):
        raise ValueError("Invalid daily snapshot")
    first = today - 364 * DAY
    first -= ((first.weekday() + 1) % 7) * DAY
    counts = {first + i * DAY: baseline.get(first + i * DAY, 0)
              for i in range((today - first).days + 1)}
    start = max(first, cutoff)
    while start <= today:
        end = min(today, start + 89 * DAY)
        for day, n in public_commits(start, end).items():
            counts[day] += max(0, n - known_public) if day == cutoff else n
        start = end + DAY
    return counts, simulation(baseline, cutoff, first)


def simulation(baseline, cutoff, first):
    """Model only the period before the earliest observation, never gaps or totals.

    Shuffle each 14-day block separately. Both recorded zeroes and busy days
    retain their frequency. Re-running tomorrow does not reshuffle the past.
    """
    window = [baseline.get(cutoff - i * DAY, 0) for i in range(14)]
    start = min((day for day, n in baseline.items() if n), default=first)
    stars = {}
    while start > first:
        block = window.copy()
        Random(start.toordinal()).shuffle(block)
        start -= 14 * DAY
        for index, count in enumerate(block):
            day = start + index * DAY
            if day >= first and count:
                stars[day] = count
    return stars


def intensity(count):
    # Keep low-frequency days legible even with large daily peaks.
    return sum(count >= threshold for threshold in (1, 5, 12, 22))


def itinerary(levels):
    """Sweep adjacent active weeks in alternating directions.

    Rows outside the real calendar are never targets. Interpolate between
    weeks, with a shallow wave across long gaps to keep the dragon swimming.
    """
    columns = (len(levels) + 6) // 7
    path = [(-2, 3)]
    pickups = []
    down = True
    for col in range(columns + 2):
        rows = [row for row, level in enumerate(levels[7*col:7*col+7]) if level]
        if not rows and col != columns + 1:
            continue
        x, y = path[-1]
        gap = col - x
        if rows and gap > 1:
            down = abs(rows[0] - y) <= abs(rows[-1] - y)
        if not down:
            rows.reverse()
        goal = rows[0] if rows else 3
        for offset in range(1, gap):
            target = y + (goal - y) * offset / gap
            if gap >= 6:
                target += 1.55 * math.sin(math.pi * round(gap / 5) * offset / gap)
            prev = path[-1][1]
            row = min(6, prev + 1, max(0, prev - 1, round(target)))
            path.append((x + offset, row))
        # Turn in the previous column if a diagonal would otherwise land
        # inside the next run of gems and visit a cell twice.
        direction = 1 if down else -1
        while (path[-1][1] - goal) * direction > 1:
            path.append((col - 1, path[-1][1] - direction))
        prev = path[-1][1]
        path.append((col, max(prev - 1, min(goal, prev + 1))))
        for dest in rows:
            while path[-1][1] != dest:
                y = path[-1][1]
                path.append((col, y + (1 if dest > y else -1)))
            pickups.append((len(path) - 1, 7 * col + dest))
        down = not down
    return path, pickups


# Pixel letters share the 7-row baseline used by the profile banner.
GLYPHS = {
    "S": (31,48,48,30,3,3,62), "t": (12,12,31,12,12,12,7),
    "a": (0,0,30,3,31,51,31), "r": (0,0,27,28,24,24,24),
    "f": (7,12,12,31,12,12,12), "l": (3,3,3,3,3,3,3),
    "R": (62,51,51,62,60,54,51), "u": (0,0,51,51,51,51,31),
    "n": (0,0,62,51,51,51,51),
}


def lettering():
    x, parts = 0, []
    for word, color, shadow in (("Starfall", "#f1f6ff", "#7b9ada"), ("Run", "#67ffe1", "#158991")):
        strokes = []
        for ch in word:
            rows = GLYPHS[ch]
            width = max(rows).bit_length()
            for y, row in enumerate(rows):
                for run in re.finditer("1+", f"{row:0{width}b}"):
                    w = len(run[0])
                    strokes.append(f"M{x+run.start()} {y}h{w}v1h-{w}z")
            x += width + 1
        shape = "".join(strokes)
        parts.append(f'<path d="{shape}" transform="translate(0 .6)" fill="{shadow}"/>'
                     f'<path d="{shape}" fill="{color}"/>')
        x += 4
    return "".join(parts)


def scene(mobile):
    image = b64encode(SCENE.read_bytes()).decode("ascii")
    width, height = (600, 621) if mobile else (1120, 417)
    left, top, sky_width, sky_height = (240, 0, 380, 146) if mobile else (455, -16, 665, 209)
    size, x = ("3.05 3.6", 26) if mobile else ("5", 34)
    shore = 146 if mobile else 181
    parts = [f'<rect width="{width}" height="{height}" fill="url(#night)"/>',
             f'<svg width="{width}" height="{shore}" overflow="hidden">',
             f'<image x="{left}" y="{top}" width="{sky_width}" height="{sky_height}" preserveAspectRatio="none" '
             f'xlink:href="data:image/webp;base64,{image}"/>',
             f'<rect x="{left}" width="{sky_width}" height="{shore}" fill="url(#haze)"/>',
             f'<rect width="{width}" height="{shore}" fill="url(#shore)"/></svg>',
             '<g fill="#a4fffc">']
    for i, (sx, sy, scale) in enumerate(((13,53,.65),(256,16,.75),(395,81,.6),(435,38,.85),
                                         (593,31,1),(752,68,.8),(907,15,.75),(1098,48,1))):
        if mobile and sx > 560:
            continue
        parts.append(f'<g transform="translate({sx} {sy}) scale({scale})"><use xlink:href="#star" '
                     f'class="twinkle" style="animation-delay:-{i*.73:.2f}s"/></g>')
    parts.append('<path fill="#9cd9ff" opacity=".5" d="M22 13h2v2h-2zM15 116h2v2h-2z'
                 'M124 10h1v1h-1zM212 153h2v2h-2zM60 147h1v1h-1zM75 92h2v2h-2z'
                 'M311 18h2v2h-2zM350 140h1v1h-1zM412 64h2v2h-2zM427 145h2v2h-2z"/>')
    parts.append(f'</g><g transform="translate({width*.72:.0f} 4)">'
                 '<path class="meteor" fill="url(#tail)" d="M0 0l75 -24L2 3H-2v-3Z"/></g>')
    parts.extend([
        f'<text x="{x}" y="36" style="font-size:{17 if mobile else 19}px;font-weight:700;letter-spacing:1.6px;fill:#76eede">&gt; GITHUB ACTIVITY</text>',
        f'<g transform="translate({x} 50) scale({size})">{lettering()}</g>',
    ])
    return "".join(parts)


def symbols():
    """Reusable pixel sprites. The gem outline is legible without a glow."""
    parts = [
        '<g id="model"><path fill="#b398ff" d="M-1 -7H1V-4H2V-2H4V-1H7V1H4V2H2V4H1V7H-1V4H-2V2H-4V1H-7V-1H-4V-2H-2V-4H-1Z"/>'
        '<path fill="#f4e9ff" d="M-1 -3H1V-1H3V1H1V3H-1V1H-3V-1H-1Z"/></g>',
        '<path id="star" d="M-1.5 -7h3v4h2v1.5H7v3H3.5V3h-2v4h-3V3h-2V1.5H-7v-3h3.5V-3h2Z"/>',
        '<g id="tile"><rect x="-8" y="-8" width="16" height="16" rx="2" fill="#1d3154"/>'
        '<path d="M-6 -7H6" stroke="#2a4268"/><path d="M-6 7H6" stroke="#182a4a"/></g>',
        '<radialGradient id="light"><stop stop-color="#ffcb50" stop-opacity=".8"/>'
        '<stop offset="1" stop-color="#ffad41" stop-opacity="0"/></radialGradient>',
        '<g id="flash" fill="#fff5b3"><use xlink:href="#star" x="-11" y="-12"/>'
        '<use xlink:href="#star" transform="translate(13 -5) scale(.7)"/>'
        '<path d="M-13 6h4v4h-4zM0 13h3v3H0zM6 -18h3v3H6z"/></g>',
        # The dragon faces right. Horns, crest, ear and snout all turn with it.
        '<g id="dragon" stroke-linejoin="round">'
        '<path fill="#081837" d="M-15 -16L-4 -12H5V-9H9V-4H14V-1H16V7H12V10H1L-7 15V9H-12V4H-15V-6H-11Z"/>'
        '<path fill="#9670ff" d="M-12 -5L-20 -3L-13 2L-17 8L-9 6L-7 11L-1 7Z"/>'
        '<path fill="#1cbbc4" d="M-10 -7H5V-4H7V-1H12V7H1V9H-6V6H-10Z"/>'
        '<path fill="#62ffe2" d="M-8 -8H4V-5H7V0H13V5H-5V2H-8Z"/>'
        '<path fill="#fffad0" d="M-4 4H7V0H13V6H10V8H1V6H-4Z"/>'
        '<path fill="#ffbd58" d="M-14 -14L-8 -9L-5 -15L-4 -8L-1 -9L-3 -5H-10Z"/>'
        '<path fill="#fffbb3" d="M-12 -12L-7 -7H-9Z"/>'
        '<path fill="#081834" d="M-1 -6H5V1H-1ZM10 1H12V3H10Z"/>'
        '<path fill="white" d="M0 -6H3V-3H0Z"/><path fill="#ff9faa" d="M-5 1H-1V3H-5Z"/></g>',
        '<g id="scale"><path d="M-6 -8H6V-6H8V6H6V8H-6V6H-8V-6H-6Z"/>'
        '<path fill="white" opacity=".58" d="M-5 -6H4V-4H-5Z"/>'
        '<path fill="#142e76" opacity=".5" d="M-3 1L0 -2L3 1L0 4Z"/></g>',
    ]
    for level, (base, face, shine) in enumerate(GEMS, 1):
        parts.append(f'<g id="gem{level}">')
        if level == 4:
            parts.append('<circle r="18" fill="url(#light)"/>')
        parts.append(f'<rect x="-8" y="-8" width="16" height="16" rx="3" fill="{base}"/>'
                     f'<path fill="{face}" d="M-6 -6H6V-4H8V1H4V3H2V5H-2V3H-4V1H-8V-4H-6Z"/>'
                     f'<path fill="{shine}" d="M-5 -6H5V-4H-3V-2H-6V-4H-5Z"/>'
                     f'<path fill="{base}" d="M-5 0H5L0 5Z"/></g>')
    return "".join(parts)


GRADIENTS = """
<linearGradient id="night" x2="0" y2="1">
 <stop stop-color="#07102b"/><stop offset=".43" stop-color="#09132d"/><stop offset="1" stop-color="#101d3b"/>
</linearGradient>
<linearGradient id="haze">
 <stop stop-color="#08112b"/><stop offset=".085" stop-color="#08112b" stop-opacity=".06"/>
 <stop offset=".28" stop-color="#08112b" stop-opacity="0"/>
</linearGradient>
<linearGradient id="shore" x2="0" y2="1">
 <stop offset=".78" stop-color="#09132d" stop-opacity="0"/><stop offset="1" stop-color="#09132d"/>
</linearGradient>
<linearGradient id="tail"><stop stop-color="#efffff"/><stop offset="1" stop-color="#5ce5ff" stop-opacity="0"/></linearGradient>
<linearGradient id="energy"><stop stop-color="#9374ff"/><stop offset=".46" stop-color="#42cfff"/><stop offset="1" stop-color="#59ffcd"/></linearGradient>"""

STYLE = """
text{font-family:Consolas,'Liberation Mono',monospace;font-size:16px;fill:#c0d9ff}
.twinkle{animation:glow 3.7s ease-in-out infinite}
.meteor{opacity:0;animation:shoot 7s linear infinite}
@keyframes glow{0%,100%{opacity:.22}50%{opacity:.9}}
@keyframes shoot{0%{opacity:0;transform:translate(18px,-7px)}6%{opacity:1}20%,100%{opacity:0;transform:translate(-169px,56px)}}
.spark{opacity:0}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def runner(path, pickups, x0, mobile):
    """One shared timeline drives the head, followers, gems and both gauges."""
    # The leading and trailing extra columns hide the loop reset. Give the
    # fully collected board a short pause and restore all gems before looping.
    period = len(path) + 14
    tick = min(.18, 42 / period)
    start = min(14, pickups[0][0] - 2) if pickups else 12

    def at(index):
        return f"{100 * index / period:.4f}%"

    def position(index):
        x, y = path[index]
        return x0 + STEP * x, 215 + STEP * y

    def animation(name, lag=0, easing="linear"):
        return f"{name} {period*tick:.4f}s {easing} {(lag-start-period)*tick:.4f}s infinite"

    movement, turns = [], []
    for i, ((x, y), (nx, ny)) in enumerate(zip(path, path[1:])):
        px, py = position(i)
        angle = round(math.degrees(math.atan2(ny-y, nx-x)))
        movement.append(f"{at(i)}{{transform:translate({px}px,{py}px)}}")
        turns.append(f"{at(i)}{{transform:rotate({angle}deg)}}")
    x, y = position(-1)
    movement.append(f"{at(len(path)-1)},100%{{transform:translate({x}px,{y}px)}}")
    styles = ["@keyframes swim{" + "".join(movement) + "}",
              "@keyframes turn{" + "".join(turns) + "}",
              f".head{{animation:{animation('turn', easing='steps(1,end)')}}}"]
    colors = ["#a0fff0", "#6affde", "#39f1e3", "#38d8ff", "#43c2ff", "#58a2ff",
              "#787dff", "#9465f7", "#ad6fff", "#bd70fd", "#d776fe", "#ea87ff"]
    body = []
    for i in range(len(colors), -1, -1):
        # The fallback pose is visible even when SVG animation is disabled.
        px, py = position(14-i)
        sprite = ('<use xlink:href="#dragon" class="head"/>' if i == 0 else
                  f'<use xlink:href="#scale" fill="{colors[i-1]}" transform="scale({1-max(0,i-5)*.087:.3f})"/>')
        body.append(f'<g transform="translate({px} {py})" style="animation:{animation("swim", i)}">{sprite}</g>')
    # Both halves of the phone view are windows onto the same strip of weeks.
    # This lets the head wrap while the tail is still in the first half.
    strip = '<g clip-path="url(#strip)">' + "".join(body) + '</g>'
    dragon = strip
    if mobile:
        dragon += '<g transform="translate(-540 204)">' + strip.replace('#strip', '#lower') + '</g>'

    def score(number):
        return f"transform:translateY({-number*28}px)"

    def fill(number):
        return f"transform:scaleX({number/max(1,len(pickups)):.6f})"

    counter, bar, bursts = ["0%{" + score(0) + "}"], ["0%{" + fill(0) + "}"], []
    for n, (frame, day) in enumerate(pickups, 1):
        t = at(frame)
        counter.append(f"{t}{{{score(n)}}}")
        bar.append(f"{t}{{{fill(n-1)}}}{at(frame+.52)}{{{fill(n)}}}")
        # Reward the pickup with a flash. Never fade older dates into the grid.
        px, py = position(frame)
        if mobile and day // 7 >= 27:
            px, py = px - 540, py + 204
        bursts.append(f'<g transform="translate({px} {py})"><use class="spark" xlink:href="#flash" '
                      f'style="animation:{animation("spark", frame)}"/></g>')
    styles += [
        "@keyframes score{" + "".join(counter) + "100%{" + score(len(pickups)) + "}}",
        "@keyframes charge{" + "".join(bar) + "100%{" + fill(len(pickups)) + "}}",
        f".score{{animation:{animation('score', easing='steps(1,end)')}}}",
        f".charge{{animation:{animation('charge')}}}",
        f"@keyframes spark{{0%{{opacity:1;transform:scale(.45)}}{at(1)}{{opacity:1;transform:scale(1)}}"
        f"{at(2.8)},100%{{opacity:0;transform:scale(1.4)}}}}",
    ]
    return "\n".join(styles), dragon + "".join(bursts)


def footer(width, active, mobile):
    y = 587 if mobile else 383
    start, end = (215 if active < 100 else 231), width - 250
    length = end - start
    ticks = "".join(f"M{i} -7v14" for i in range(16, length, 16))
    digits = "".join(f'<text x="0" y="{n*28+7}" text-anchor="end">{n:02}</text>'
                     for n in range(active+1))
    label = "DAY" if active == 1 else "DAYS"
    legend = "".join(f'<use x="{i*22}" xlink:href="#{("gem"+str(i)) if i else "tile"}"/>'
                     for i in range(5))
    return (
        f'<g transform="translate(0 {y})">'
        f'<path stroke="#23375c" stroke-width="1.5" d="M28 -29H{width-28}"/>'
        '<use xlink:href="#gem4" transform="translate(43 0) scale(1.2)"/>'
        '<g transform="translate(100 0)" clip-path="url(#digit)">'
        f'<g class="score" transform="translate(0 {-active*28})">{digits}</g></g>'
        f'<text x="108" y="6" style="font-size:17px">/ {active} {label}</text>'
        f'<g transform="translate({start} 0)">'
        f'<rect y="-6" width="{length}" height="12" rx="2" fill="#26395f"/>'
        f'<rect class="charge" y="-6" width="{length}" height="12" rx="2" '
        f'transform="scale({int(bool(active))} 1)" fill="url(#energy)"/>'
        f'<path d="{ticks}" fill="none" stroke="#101c38" stroke-width="2"/></g>'
        f'<g transform="translate({width-173} 0)"><text x="-19" y="6" text-anchor="end">Less</text>'
        f'{legend}<text x="106" y="6">More</text></g></g>'
    )


def render(counts, estimates, mobile=False):
    days = sorted(counts)
    total = sum(counts.values())
    if (not 365 <= len(days) <= 371 or days[0].weekday() != 6
            or (days[-1] - days[0]).days + 1 != len(days)
            or any(type(n) is not int or n < 0 for n in counts.values())):
        raise ValueError("Expected a complete calendar of daily totals")
    if any(d not in counts or counts[d] or n <= 0 for d, n in estimates.items()):
        raise ValueError("Simulation must never overlap recorded activity")
    columns = (len(days) + 6) // 7
    levels = [intensity(counts[d]) for d in days]
    width, height = (600, 621) if mobile else (1120, 417)
    x0 = 40 if mobile else (width - (columns-1) * STEP) // 2
    route, hits = itinerary(levels)
    styles, dragon = runner(route, hits, x0, mobile)
    label = f"{total:,} commit{'s' if total != 1 else ''}"
    # The day inspector reads only this minimal, anonymous series from its image.
    series = json.dumps({"first": str(days[0]), "counts": [counts[d] for d in days],
                         "stars": [i for i, d in enumerate(days) if d in estimates]})
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">lv-xiaoke · Starfall Run · {label} in the last year</title>',
        f'<metadata id="series">{series}</metadata>',
        f'<desc id="desc">Combined commit calendar from {days[0]} to {days[-1]}. '
        f'{len(hits)} active days. Each crystal marks one active day. '
        'Star markers simulate the period before available records using a 14-day sample. '
        'They never count toward commits or active days.</desc>',
        '<defs>', GRADIENTS, symbols(),
        f'<clipPath id="card"><rect width="{width}" height="{height}" rx="18"/></clipPath>',
        '<clipPath id="digit"><rect x="-42" y="-14" width="44" height="28"/></clipPath>',
        f'<clipPath id="strip"><rect x="{x0-16}" y="197" width="{586-x0 if mobile else width-2*x0+32}" height="155"/></clipPath>',
        f'<clipPath id="lower"><rect x="570" y="197" width="{(columns-27)*STEP+6}" height="155"/></clipPath>',
        '</defs>',
        '<style>', STYLE, '.score text{font-size:21px;font-weight:700;fill:#ffde87}', styles, '</style>',
        '<g clip-path="url(#card)">', scene(mobile),
    ]
    x = 26 if mobile else 34
    if mobile:
        parts += [f'<text x="26" y="104" style="font-size:20px;font-weight:bold;fill:white">{label}</text>',
                  '<text x="26" y="126" style="font-size:16px">in the last year</text>']
    else:
        parts.append(f'<text x="34" y="121" style="font-size:20px;fill:white">{label} in the last year</text>')
    if estimates:
        hint = "Simulated pace" if mobile else "Simulated days · 14-day pace"
        parts.append(f'<use xlink:href="#model" x="{x+7}" y="148"/>'
                     f'<text x="{x+24}" y="154" style="fill:#c5b5ff;font-size:16px">{hint}</text>')

    for i, (day, level) in enumerate(zip(days, levels)):
        col, row = divmod(i, 7)
        panel = int(mobile and col >= 27)
        x = x0 + STEP * (col - panel*27)
        y = 215 + 204 * panel
        if day.day == 1 and col <= columns - 2:
            # A month starting in the last column mainly falls in panel two.
            mx, my = (32, 397) if mobile and col == 26 else (x-8, y-22)
            parts.append(f'<text x="{mx}" y="{my}">{MONTHS[day.month-1]}</text>')
        parts.append(f'<use xlink:href="#tile" x="{x}" y="{y + row*STEP}"/>')
        if level:
            parts.append(f'<use xlink:href="#gem{level}" x="{x}" y="{y + row*STEP}">'
                         f'<title>{day} · {counts[day]} commits</title></use>')
        elif day in estimates:
            style = f'opacity:{0.40 + .145 * intensity(estimates[day]):.3f}'
            parts.append(f'<use xlink:href="#model" x="{x}" y="{y + row*STEP}" style="{style}">'
                         f'<title>{day} · simulated, excluded from totals</title></use>')
    parts.extend([
        dragon, footer(width, len(hits), mobile), '</g>',
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="17" fill="none" stroke="#2d4674" stroke-width="1.5"/>',
        '</svg>\n'
    ])
    return "\n".join(parts)


def publish(counts, estimates):
    """Stage both sizes and the real daily totals before replacing any files."""
    with TemporaryDirectory(dir=ASSETS) as temp:
        targets = ["activity.svg", "activity-mobile.svg"]
        for filename in targets:
            svg = render(counts, estimates, mobile=filename == "activity-mobile.svg")
            ElementTree.fromstring(svg)
            (Path(temp) / filename).write_bytes(svg.encode("utf-8"))
        daily = "activity-daily.csv"
        with (Path(temp) / daily).open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["date", "commits"])
            writer.writerows(sorted(counts.items()))
        for filename in [*targets, daily]:
            (Path(temp) / filename).replace(ASSETS / filename)


def main():
    counts, estimates = read_counts(datetime.now(timezone.utc).date())
    publish(counts, estimates)
    print(f"Rendered {sum(counts.values())} commits across {sum(bool(n) for n in counts.values())} days")


if __name__ == "__main__":
    main()
