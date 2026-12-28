"""Run from the repository root with python -m unittest discover -s tests."""

import csv
import json
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

from scripts import activity
from scripts.activity import CREATED, DAY, itinerary, read_counts, render, window_start

HREF = "{http://www.w3.org/1999/xlink}href"


class ActivityTest(unittest.TestCase):
    def setUp(self):
        self.first = date(2026, 4, 27)
        self.today = date(2026, 12, 28)
        self.counts = {self.first + i * DAY: (1, 6, 14, 26, 0)[i % 5]
                       for i in reversed(range(246))}

    def test_order_and_accessibility(self):
        svg = render(self.counts)
        root = ElementTree.fromstring(svg)
        self.assertIn(f"{sum(self.counts.values()):,} commits", svg)
        self.assertIn("from 2026-04-27 to 2026-12-28", svg)
        self.assertIn("Apr 27 – Dec 28, 2026", svg)
        self.assertIn("prefers-reduced-motion", svg)
        self.assertNotIn("@keyframes take", svg)
        self.assertEqual(root.get("viewBox"), "0 0 1120 483")
        self.assertIn("197 active days", svg)
        ids = {e.get("id") for e in root.iter() if e.get("id")}
        for use in root.findall(".//{*}use"):
            self.assertIn(use.get(HREF)[1:], ids)
        self.assertTrue(root.find(".//{*}image").get(HREF).startswith("data:image/webp;base64,"))

    def test_both_sizes_map_every_real_day_once(self):
        for mobile in (True, False):
            svg = render(self.counts, mobile=mobile)
            root = ElementTree.fromstring(svg)
            series = json.loads(root.find(".//{*}metadata").text)
            self.assertEqual(set(series), {"first", "counts", "layout"})
            self.assertEqual(series["first"], "2026-04-27")
            self.assertEqual(series["counts"], [self.counts[d] for d in sorted(self.counts)])
            layout = series["layout"]
            self.assertEqual(layout["offset"], 1)
            self.assertEqual(layout["split"], 18 if mobile else 36)
            self.assertEqual(root.get("viewBox"), "0 0 600 761" if mobile else "0 0 1120 483")
            months = [e for e in root.findall(".//{*}text") if e.text in activity.MONTHS]
            self.assertEqual([m.text for m in months], activity.MONTHS[3:])
            self.assertGreater(float(months[1].get("x")) - float(months[0].get("x")), 32)
            tiles, gems = [], {}
            for use in root.findall(".//{*}use[@y]"):
                pos = (float(use.get("x")), float(use.get("y")))
                if use.get(HREF) == "#tile":
                    tiles.append(pos)
                elif use.get(HREF).startswith("#gem"):
                    gems[pos] = use.get(HREF)
            self.assertEqual(len(tiles), 246)
            self.assertEqual(tiles[0], (0, 20))
            self.assertNotIn((0, 0), tiles)
            self.assertEqual(len(gems), 197)
            self.assertEqual(svg.count('class="pickup"'), len(gems))
            self.assertEqual(svg.count('class="spark"'), len(gems))
            for i, pos in enumerate(tiles):
                col, row = divmod(i + 1, 7)
                panel, column = divmod(col, layout["split"])
                self.assertEqual(pos[0], 20 * column)
                self.assertAlmostEqual(pos[1] * layout["step"] / 20,
                                       row * layout["step"] + panel * layout["dy"], places=4)
                level = (i + 1) % 5
                self.assertEqual(gems.get(pos), f"#gem{level}" if level else None)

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
        for end, busy in [(CREATED, 0), (CREATED + DAY, 1), (date(2027, 4, 27), 1),
                          (date(2028, 2, 29), 1), (date(2028, 3, 4), 0)]:
            first = window_start(end)
            length = (end - first).days + 1
            self.assertGreaterEqual(first, self.first)
            if first != self.first:
                self.assertEqual(first.weekday(), 6)
                self.assertIn(length, range(365, 372))
            counts = {first + i * DAY: busy for i in range(length)}
            active = length * busy
            for mobile in (True, False):
                svg = render(counts, mobile=mobile)
                ElementTree.fromstring(svg)
                self.assertEqual(svg.count('class="spark"'), active)
                self.assertNotIn("nan%", svg)
                self.assertLess(len(svg.encode()), 1_000_000)

    def test_failed_mobile_render_preserves_all_published_files(self):
        with TemporaryDirectory() as scratch, patch.object(activity, "ASSETS", Path(scratch)):
            files = [Path(scratch) / name for name in ("activity.svg", "activity-mobile.svg", "activity-daily.csv")]
            for f in files:
                f.write_text("original", encoding="utf-8")
            with patch.object(activity, "render", side_effect=["<svg/>", "malformed"]):
                with self.assertRaises(ElementTree.ParseError):
                    activity.publish(self.counts)
            self.assertEqual([f.read_text(encoding="utf-8") for f in files], ["original"] * 3)

    def test_reject_invalid_or_pre_registration_records(self):
        for extra in ({self.first - DAY: 0}, {self.first: -1}, {self.first: 1.2}):
            with self.assertRaises(ValueError):
                render({**self.counts, **extra})
        del self.counts[self.first + 50 * DAY]
        with self.assertRaises(ValueError):
            render(self.counts)

    def test_no_activity_before_registration_or_in_empty_intervals(self):
        self.assertEqual(CREATED, self.first)
        snapshot = json.loads(activity.SNAPSHOT.read_text(encoding="utf-8"))
        self.assertGreaterEqual(min(snapshot["daily"]), str(self.first))
        counts = {d: int(d == self.today) for d in self.counts}
        for mobile in (True, False):
            svg = render(counts, mobile=mobile)
            series = json.loads(ElementTree.fromstring(svg).find(".//{*}metadata").text)
            self.assertEqual(series["counts"], [0] * 245 + [1])
            self.assertEqual(svg.count('class="pickup"'), 1)
            self.assertEqual(svg.count('class="spark"'), 1)
            self.assertIn("/ 1 GEM<", svg)

    def test_snapshot_ignores_earlier_dates_and_avoids_double_counting(self):
        data = {"through": str(self.today), "public_on_last_day": 4,
                "daily": {"2026-04-23": 1, "2026-04-24": 3, "2026-04-25": 1,
                          str(self.first): 1, str(self.today): 12}}
        with TemporaryDirectory() as tmp, patch.object(activity, "public_commits") as commits:
            path = Path(tmp) / "sample.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            commits.return_value = {self.today: 6, self.today + DAY: 5}
            counts = read_counts(self.today + DAY, path)
            self.assertEqual(min(counts), self.first)
            self.assertEqual(counts[self.first], 1)
            self.assertEqual(sum(counts.values()), 20)
            self.assertEqual(counts[self.today], 14)
            commits.return_value = {}
            later = read_counts(self.today + 380 * DAY, path)
            self.assertEqual(sum(later.values()), 0)

    def test_api_filtering_and_incomplete_response(self):
        def repo(private, more=False):
            return {"repository": {"isPrivate": private},
                    "contributions": {"nodes": [{"occurredAt": str(self.today), "commitCount": 2}],
                                      "pageInfo": {"hasNextPage": more}}}
        rows = [repo(False), repo(True), repo(False)]
        def payload():
            return json.dumps({"data":{"user":{"contributionsCollection":{"commitContributionsByRepository": rows}}}})
        with patch.object(activity.subprocess, "run") as run:
            run.return_value.stdout = payload()
            self.assertEqual(activity.public_commits(self.today,self.today), {self.today: 4})
            rows.append(repo(False, True))
            run.return_value.stdout = payload()
            with self.assertRaises(ValueError):
                activity.public_commits(self.today,self.today)
            run.return_value.stdout = '{"errors":[{}]}'
            with self.assertRaises(ValueError):
                activity.public_commits(self.today,self.today)

    def test_export_contains_only_recorded_daily_totals(self):
        with TemporaryDirectory() as scratch:
            path = Path(scratch)
            with patch.object(activity, "ASSETS", path):
                activity.publish(self.counts)
            with (path / "activity-daily.csv").open(encoding="utf-8") as file:
                reader = csv.DictReader(file)
                self.assertEqual(reader.fieldnames, ["date", "commits"])
                self.assertEqual({date.fromisoformat(r["date"]): int(r["commits"]) for r in reader},
                                 self.counts)
