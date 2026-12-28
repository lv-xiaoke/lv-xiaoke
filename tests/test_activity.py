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
from scripts.activity import DAY, itinerary, read_counts, render, simulation

HREF = "{http://www.w3.org/1999/xlink}href"


class ActivityTest(unittest.TestCase):
    def setUp(self):
        self.first = date(2025, 12, 28)
        self.today = self.first + 365 * DAY
        self.counts = {self.first + i * DAY: (0, 1, 6, 14, 26)[i % 5]
                       for i in reversed(range(366))}

    def test_order_and_accessibility(self):
        svg = render(self.counts, {})
        root = ElementTree.fromstring(svg)
        self.assertIn("3,431 commits", svg)
        self.assertIn("from 2025-12-28 to 2026-12-28", svg)
        self.assertIn("prefers-reduced-motion", svg)
        self.assertNotIn("@keyframes take", svg)
        self.assertEqual(root.get("viewBox"), "0 0 1120 417")
        self.assertIn("292 active days", svg)
        ids = {e.get("id") for e in root.iter() if e.get("id")}
        for use in root.findall(".//{*}use"):
            self.assertIn(use.get(HREF)[1:], ids)
        self.assertTrue(root.find(".//{*}image").get(HREF).startswith("data:image/webp;base64,"))

    def test_both_sizes_map_every_real_day_once(self):
        for mobile in (True, False):
            root = ElementTree.fromstring(render(self.counts, {}, mobile))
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
        for length, active in ((365, 0), (366, 1), (370, 370), (371, 371)):
            counts = {self.first + i * DAY: int(i < active) for i in range(length)}
            for mobile in (True, False):
                svg = render(counts, {}, mobile)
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
                    activity.publish(self.counts, {})
            self.assertEqual([f.read_text(encoding="utf-8") for f in files], ["original"] * 3)

    def test_reject_invalid_or_overlapping_records(self):
        with self.assertRaises(ValueError):
            render(self.counts, {self.first + DAY: 1})
        with self.assertRaises(ValueError):
            render({**self.counts, self.first: -1}, {})
        del self.counts[self.first + 50 * DAY]
        with self.assertRaises(ValueError):
            render(self.counts, {})

    def test_simulation_uses_complete_fortnights_without_replacing_real_dates(self):
        sample = [0, 10, 2, 0, 3, 2, 1, 0, 11, 3, 7, 0, 2, 3]
        earliest = self.first + 28 * DAY
        archived = {self.today - i * DAY: n for i,n in enumerate(sample)}
        archived[earliest] = 2
        stars = simulation(archived, self.today, self.first)
        self.assertTrue(all(d < earliest for d in stars))
        self.assertEqual(stars, simulation(archived, self.today, self.first))
        for start in (self.first, self.first + 14 * DAY):
            self.assertCountEqual([stars.get(start + i * DAY, 0) for i in range(14)], sample)
        counts = {day: archived.get(day, 0) for day in self.counts}
        for mobile in (True, False):
            svg = render(counts, stars, mobile)
            series = json.loads(ElementTree.fromstring(svg).find(".//{*}metadata").text)
            self.assertEqual(series["first"], str(self.first))
            self.assertEqual(series["counts"], [counts[d] for d in sorted(counts)])
            self.assertCountEqual(series["stars"], [(d - self.first).days for d in stars])
            self.assertIn("Simulated", svg)
            self.assertIn(f"{sum(sample)+2} commits in the last year", svg)
            self.assertIn("11 active days", svg)
            self.assertEqual(svg.count('class="spark"'), 11)
            self.assertEqual(svg.count("simulated, excluded from totals"), len(stars))

    def test_snapshot_does_not_double_count_last_day_or_future_commits(self):
        data = {"through": str(self.today), "public_on_last_day": 4,
                "daily": {str(self.today): 12, str(self.today - DAY): 3}}
        with TemporaryDirectory() as tmp, patch.object(activity,"public_commits") as commits:
            path = Path(tmp) / "sample.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            commits.return_value = {self.today: 6, self.today + DAY: 5}
            counts, _ = read_counts(self.today + DAY, path)
            self.assertEqual(sum(counts.values()), 22)
            self.assertEqual(counts[self.today], 14)
            commits.return_value = {}
            later, stars = read_counts(self.today + 380 * DAY, path)
            self.assertEqual(sum(later.values()), 0)
            self.assertFalse(stars)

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
            (path / "starfall.webp").write_bytes((activity.ASSETS / "starfall.webp").read_bytes())
            with patch.object(activity, "ASSETS", path):
                activity.publish(self.counts, {self.first: 14})
            with (path / "activity-daily.csv").open(encoding="utf-8") as file:
                reader = csv.DictReader(file)
                self.assertEqual(reader.fieldnames, ["date", "commits"])
                self.assertEqual({date.fromisoformat(r["date"]): int(r["commits"]) for r in reader},
                                 self.counts)
