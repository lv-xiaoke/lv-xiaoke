import json
import unittest
from unittest.mock import patch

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
    def test_only_public_external_merges_by_user(self):
        items = [pr(1), pr(2, mergedAt=None), pr(3, f"{sync.USER.upper()}/mine"),
                 pr(4, author={"login": "someone-else"}), pr(5)]
        items[-1]["repository"]["visibility"] = "PRIVATE"
        result = sync.render_public_merged(items)
        self.assertIn("1 merged PR]", result)
        self.assertIn("1 project**", result)
        self.assertIn("Update 1", result)
        with self.assertRaises(RuntimeError):
            sync.render_public_merged(items[1:])

    def test_grouped_summary_and_complete_escaped_details(self):
        items = [pr(1), pr(2), pr(3), pr(4, "other/project", title="A | B\n</details> [x](url)")]
        result = sync.render_public_merged(items)
        self.assertEqual(result, sync.render_public_merged(reversed(items)))
        summary, details = result.split("<details>")
        self.assertIn("4 merged PRs", summary)
        self.assertIn("2 projects", summary)
        self.assertEqual(summary.count("<strong>Orca</strong>"), 1)
        self.assertNotIn(">+", summary)
        for item in items:
            self.assertIn(item["url"], summary)
            self.assertIn(item["url"], details)
        self.assertEqual(details.count("</details>"), 1)
        self.assertIn(r"A \| B \</details\> \[x\](url)", details)
        self.assertIn("1,234 stars", details)
        self.assertIn("2026-12-01", details)

    def test_featured_pr_links_wrap_without_truncation(self):
        items = [pr(number) for number in range(1, 10)]
        summary = sync.render_public_merged(items).split("<details>")[0]
        self.assertNotIn(">+", summary)
        self.assertEqual([row.count("/pull/") for row in summary.split("<br>")], [4, 4, 1])
        for item in items:
            link = f'<a href="{item["url"]}">#{item["number"]}</a>'
            self.assertEqual(summary.count(link), 1)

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
