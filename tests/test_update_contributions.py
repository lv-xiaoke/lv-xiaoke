import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

from scripts import update_contributions as sync


def pr(number, repo="stablyai/orca", **overrides):
    return {
        "number": number,
        "author": {"login": sync.USER},
        "repository": {"nameWithOwner": repo, "visibility": "PUBLIC", "stargazerCount": 1234},
        "url": f"https://github.com/{repo}/pull/{number}",
        "mergedAt": "2026-12-01T10:00:00Z",
        "title": f"Update {number}",
        **overrides,
    }


def page(item, cursor=None):
    return json.dumps({"data": {"search": {
        "issueCount": 2, "nodes": [item],
        "pageInfo": {"hasNextPage": bool(cursor), "endCursor": cursor},
    }}})


class ContributionsTest(unittest.TestCase):
    def test_upstream_cards_link_to_authors_merged_prs(self):
        # Cards stay outside the block replaced by the scheduled sync.
        header = sync.README.read_text(encoding="utf-8").split(sync.START)[0]
        cards = re.findall(r'<a href="(https://github.com/[^"]+/pulls\?[^"]+)"[^>]*>(.*?)</a>',
                           header, re.DOTALL)
        self.assertEqual(len(cards), 6)
        self.assertEqual(len({urlsplit(url).path for url, _ in cards}), 6)
        for url, picture in cards:
            target = urlsplit(url)
            repo = target.path.removesuffix("/pulls").lstrip("/").lower()
            label, icon, _ = sync.PROJECTS[repo]
            with self.subTest(repo=repo):
                self.assertEqual(parse_qs(target.query),
                                 {"q": [f"is:pr is:merged author:{sync.USER}"]})
                for attr, suffix in [("src", ""), ("srcset", "-mobile")]:
                    path = f"./assets/upstream/{icon}{suffix}.svg"
                    self.assertIn(f'{attr}="{path}"', picture)
                    root = ElementTree.parse(sync.README.parent / path).getroot()
                    self.assertIn(label, root.findtext("{*}title"))

    def test_only_public_external_merges_by_user(self):
        items = [pr(1), pr(2, mergedAt=None), pr(3, f"{sync.USER.upper()}/mine"),
                 pr(4, author={"login": "someone-else"}), pr(5)]
        items[-1]["repository"]["visibility"] = "PRIVATE"
        result = sync.render_public_merged(items)
        self.assertIn("1 merged PR<", result)
        self.assertIn("1 project ·", result)
        self.assertNotIn("<details", result)
        self.assertIn("Update 1", result)
        with self.assertRaises(RuntimeError):
            sync.render_public_merged(items[1:])

    def test_grouped_summary_and_complete_escaped_details(self):
        items = [pr(1), pr(2), pr(3), pr(4, "other/project", title="A | B\n</details> [x](url)")]
        result = sync.render_public_merged(items)
        self.assertEqual(result, sync.render_public_merged(reversed(items)))
        self.assertIn("4 merged PRs", result)
        self.assertIn("2 projects", result)
        self.assertEqual(result.count(" Orca</a>"), 1)
        self.assertNotIn(">+", result)
        for item in items:
            self.assertEqual(result.count(item["url"]), 1)
        self.assertEqual(result.count("</details>"), 1)
        self.assertIn("A | B &lt;/details&gt; [x](url)", result)
        self.assertIn("1,234", result)
        self.assertIn("2026-12-01", result)

    def test_project_preview_uses_latest_merge_not_highest_number(self):
        items = [
            pr(76102, mergedAt="2026-12-21T15:00:00Z"),
            pr(69864, mergedAt="2026-12-23T09:00:00Z"),
            pr(76101, mergedAt="2026-12-21T15:00:00Z"),
        ]
        result = sync.render_public_merged(items)
        preview, rest = result.split("</summary>")
        self.assertIn(">#69864</a>", preview)
        self.assertLess(rest.index(">#76102</a>"), rest.index(">#76101</a>"))
        self.assertEqual(result, sync.render_public_merged(reversed(items)))

    def test_merged_pr_links_stay_visible_without_truncation(self):
        items = [pr(number) for number in range(1, 10)]
        result = sync.render_public_merged(items)
        self.assertNotIn(">+", result)
        self.assertIn("<details open>", result)
        self.assertIn("9 PRs", result)
        for item in items:
            self.assertEqual(result.count(item["url"]), 1)
            self.assertIn(f'>#{item["number"]}</a>', result)
            self.assertIn(f"Update {item['number']}", result)

    def test_table_has_every_project_sorted_by_upstream_stars(self):
        items = [pr(i, f"owner/project-{i}") for i in range(1, 8)]
        for i, item in enumerate(items):
            item["repository"]["stargazerCount"] = 110000 + i
        result = sync.render_public_merged(items)
        self.assertIn("Repositories</a>", result)
        self.assertIn(">Stars</th>", result)
        self.assertIn("Pull requests &amp; status", result)
        self.assertIn("110,006", result)
        self.assertEqual(result.count("&nbsp;Merged"), 7)
        self.assertEqual(re.findall(r' project-(\d)</a>', result), list("7654321"))
        self.assertEqual(result, sync.render_public_merged(reversed(items)))

    def test_project_art_is_local_and_valid(self):
        items = [pr(i, name) for i, name in enumerate(sync.PROJECTS, 1)]
        items.append(pr(88, "new-org/new-project"))
        result = sync.render_public_merged(items)
        images = set(re.findall(r'img src="([^"]+)"', result))
        self.assertGreater(len(images), len(items))
        for src in images:
            self.assertTrue(src.startswith("./assets/"), src)
            svg = Path(__file__).resolve().parents[1] / src
            self.assertTrue(ElementTree.parse(svg).getroot().tag.endswith("svg"))

    @patch.object(sync.subprocess, "check_output")
    def test_pagination_rejects_partial_or_duplicate_results(self, gh):
        gh.side_effect = [page(pr(1), "next"), page(pr(2))]
        self.assertEqual(sync.fetch(), [pr(1), pr(2)])
        self.assertIn("cursor=next", gh.call_args.args[0])
        for responses in ([page(pr(1))], [page(pr(1), "next"), page(pr(1))]):
            gh.side_effect = responses
            with self.assertRaises(RuntimeError):
                sync.fetch()

    @patch.object(sync, "fetch", return_value=[pr(1)])
    @patch.object(sync, "README")
    def test_preserves_surrounding_text_and_skips_unchanged_content(self, readme, fetch):
        readme.read_text.return_value = f"head\n{sync.START}\nold\n{sync.END}\ntail"
        with patch("sys.argv", ["sync"]):
            sync.main()
            updated = readme.write_text.call_args.args[0]
            self.assertTrue(updated.startswith(f"head\n{sync.START}\n"))
            self.assertTrue(updated.endswith(f"\n{sync.END}\ntail"))
            readme.read_text.return_value = updated
            sync.main()
            readme.write_text.assert_called_once()
            fetch.assert_called_with(sync.MERGED_SEARCH)
