"""Run from repository root with python -m unittest discover -s tests."""

import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

from scripts import activity
from scripts.activity import Calendar, itinerary, render


HREF = "{http://www.w3.org/1999/xlink}href"


class ActivityTest(unittest.TestCase):
    def setUp(self):
        self.first = date(2025, 12, 28)
        self.today = self.first + timedelta(days=365)
        self.calendar = Calendar()
        self.calendar.feed('<h2 id="js-contribution-activity-description">'
                           '1,234 contributions in the last year</h2>')
        for i in reversed(range(366)):
            day = self.first + timedelta(days=i)
            self.calendar.feed(f'<td data-date="{day}" data-level="{i % 5}"></td>')
        self.calendar.close()

    def test_order_and_accessibility(self):
        svg = render(self.calendar, self.today)
        root = ElementTree.fromstring(svg)
        self.assertIn("1,234 contributions", svg)
        self.assertIn("from 2025-12-28 to 2026-12-28", svg)
        self.assertIn("prefers-reduced-motion", svg)
        self.assertEqual(root.get("viewBox"), "0 0 1120 417")
        self.assertIn("292 active days", svg)
        ids = {e.get("id") for e in root.iter() if e.get("id")}
        for use in root.findall(".//{*}use"):
            self.assertIn(use.get(HREF)[1:], ids)
        self.assertTrue(root.find(".//{*}image").get(HREF).startswith("data:image/webp;base64,"))

    def test_both_sizes_map_every_real_day_once(self):
        for mobile in (True, False):
            root = ElementTree.fromstring(render(self.calendar, self.today, mobile))
            tiles, gems = [], {}
            for use in root.findall(".//{*}use[@y]"):
                pos = (int(use.get("x")), int(use.get("y")))
                if use.get(HREF) == "#tile":
                    tiles.append(pos)
                elif use.get(HREF).startswith("#gem"):
                    gems[pos] = use.get(HREF)
            self.assertEqual(len(tiles), 366)
            self.assertEqual(len(gems), 292)
            for i, pos in enumerate(tiles):
                col, row = divmod(i, 7)
                panel = int(mobile and col >= 27)
                self.assertEqual(pos, (40 + 20*(col - 27*panel), 215 + row*20 + panel*204))
                self.assertEqual(gems.get(pos), f"#gem{i%5}" if i%5 else None)
            if mobile:
                self.assertEqual(root.get("viewBox"), "0 0 600 621")
                july = next(e for e in root.findall(".//{*}text") if e.text == "Jul")
                self.assertEqual(july.get("y"), "397")

    def test_pickups_follow_a_continuous_route(self):
        for indices in ([], [0], [365], [6, 7, 9, 13, 25, 26, 188, 189, 365],
                        list(range(0, 366, 17)), list(range(373))):
            levels = [int(i in indices) for i in range(max(indices + [365])+1)]
            path, hits = itinerary(levels)
            self.assertCountEqual([day for _, day in hits], indices)
            expected = {divmod(day, 7): day for day in indices}
            self.assertEqual(hits, [(n, expected[p]) for n, p in enumerate(path) if p in expected])
            for (x, y), (nx, ny) in zip(path, path[1:]):
                self.assertIn(nx - x, (0, 1))
                self.assertIn(ny, range(7))
                self.assertEqual(max(nx-x, abs(ny-y)), 1)

    def test_empty_full_and_leap_calendars(self):
        for length, active in ((365, 0), (371, 1), (372, 372), (373, 373)):
            days = [self.first + timedelta(days=i) for i in range(length)]
            self.calendar.heading = f"{active} contributions"
            self.calendar.days = {day: int(i < active) for i, day in enumerate(days)}
            for mobile in (True, False):
                svg = render(self.calendar, days[-1], mobile)
                ElementTree.fromstring(svg)
                self.assertEqual(svg.count('class="spark"'), active)
                self.assertNotIn("nan%", svg)
                self.assertLess(len(svg.encode()), 1_000_000)

    def test_failed_mobile_render_preserves_both_published_files(self):
        with TemporaryDirectory() as scratch, patch.object(activity, "ASSETS", Path(scratch)):
            files = [Path(scratch) / name for name in ("activity.svg", "activity-mobile.svg")]
            for f in files:
                f.write_text("original", encoding="utf-8")
            with patch.object(activity, "render", side_effect=["<svg/>", "malformed"]):
                with self.assertRaises(ElementTree.ParseError):
                    activity.publish(self.calendar, self.today)
            self.assertEqual([f.read_text(encoding="utf-8") for f in files], ["original"] * 2)

    def test_gaps_and_stale_data_rejected(self):
        with self.assertRaises(ValueError):
            render(self.calendar, self.today + timedelta(days=3))
        del self.calendar.days[self.first + timedelta(days=45)]
        with self.assertRaises(ValueError):
            render(self.calendar, self.today)

    def test_bad_cell_rejected(self):
        for day, level in ((self.first, 0), (self.today + timedelta(days=1), 5)):
            with self.assertRaises(ValueError):
                self.calendar.feed(f'<td data-date="{day}" data-level="{level}"></td>')

    def test_count_disagreement_rejected(self):
        self.calendar.heading = "0 contributions in the last year"
        with self.assertRaises(ValueError):
            render(self.calendar, self.today)
