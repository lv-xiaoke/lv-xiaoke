"""Run from repository root with python -m unittest discover -s tests."""

import unittest
from datetime import date, timedelta
from xml.etree import ElementTree

from scripts.activity import Calendar, render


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
        ElementTree.fromstring(svg)
        self.assertIn("1,234 contributions", svg)
        self.assertIn("from 2025-12-28 to 2026-12-28", svg)
        self.assertIn("prefers-reduced-motion", svg)
        self.assertIn("M16 68h16v16h-16z", svg)
        self.assertEqual(svg.count("h16v16h-16z"), 366)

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
