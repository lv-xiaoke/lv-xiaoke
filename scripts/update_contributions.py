"""Refresh merged public external pull requests in the profile README.

Usage:
  python3 scripts/update_contributions.py          # Update README.md (Merged PRs only)
  python3 scripts/update_contributions.py --todo   # Print personal PR follow-up board to stdout only
"""
import argparse
import json
import subprocess
from pathlib import Path

USER = "lv-xiaoke"
README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- contributions:start -->"
END = "<!-- contributions:end -->"
QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 100, after: $cursor) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        author { login }
        number title state isDraft mergedAt updatedAt url
        statusCheckRollup { state }
        repository { nameWithOwner visibility stargazerCount }
      }
    }
  }
}
"""


def fetch():
    query = f"author:{USER} is:pr is:public -user:{USER}"
    args = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"q={query}"]
    items, cursor = [], None
    while True:
        page = ["-f", f"cursor={cursor}"] if cursor else []
        result = json.loads(subprocess.check_output(args + page))
        if result.get("errors"):
            raise RuntimeError("GitHub returned an incomplete response")
        data = result["data"]["search"]
        items.extend(data["nodes"])
        if not data["pageInfo"]["hasNextPage"]:
            if len(items) != data["issueCount"]:
                raise RuntimeError("Missing search results. Keeping the previous table.")
            return items
        cursor = data["pageInfo"]["endCursor"]


def filter_external(items):
    external = []
    for item in items:
        repo = item.get("repository") or {}
        author = item.get("author") or {}
        name_with_owner = repo.get("nameWithOwner", "")
        owner = name_with_owner.split("/", 1)[0] if "/" in name_with_owner else ""
        if (
            repo.get("visibility") == "PUBLIC"
            and owner.lower() != USER.lower()
            and author.get("login", "").lower() == USER.lower()
        ):
            external.append(item)
    return external


def escape_cell(text: str) -> str:
    return text.replace("|", "\\|").strip()


def render_public_merged(items) -> str:
    external = filter_external(items)
    merged = [item for item in external if item.get("mergedAt")]
    if not merged:
        raise RuntimeError("No merged external contributions found. Keeping the previous table.")

    merged.sort(
        key=lambda item: (
            -item["repository"]["stargazerCount"],
            item["repository"]["nameWithOwner"].lower(),
            -item["number"],
        )
    )

    lines = [
        "| Project | Stars | Pull Request | Merged |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for item in merged:
        repo = item["repository"]["nameWithOwner"]
        stars = f"{item['repository']['stargazerCount']:,}"
        title = escape_cell(item["title"])
        merged_month = item["mergedAt"][:7]
        lines.append(
            f"| [{repo}](https://github.com/{repo}) | {stars} | [#{item['number']}]({item['url']}) {title} | {merged_month} |"
        )
    return "\n".join(lines)


def classify_todo(item):
    if item.get("mergedAt"):
        return "已合并", "已合入主干。"
    if item.get("state") == "CLOSED":
        return "已关闭（未合并）", "查看关闭原因，决定修复重提或归档。"
    rollup = item.get("statusCheckRollup") or {}
    checks = rollup.get("state")
    if checks in {"FAILURE", "ERROR"}:
        return "待你处理（CI 失败）", "修复失败检查后推送更新。"
    if checks in {None, "EXPECTED", "PENDING"}:
        return "待你处理（CI 待确认）", "确认 CI 或检查状态，必要时补充测试。"
    return "等待维护者审查", "CI 已通过，等待维护者 Review。"


def render_private_todo(items) -> str:
    external = filter_external(items)
    for item in external:
        item["bucket"], item["next_action"] = classify_todo(item)

    buckets = [
        "待你处理（CI 失败）",
        "待你处理（CI 待确认）",
        "等待维护者审查",
        "已合并",
        "已关闭（未合并）",
    ]
    lines = []
    for bucket in buckets:
        selected = [item for item in external if item["bucket"] == bucket]
        if not selected:
            continue
        selected.sort(
            key=lambda item: (
                -item["repository"]["stargazerCount"],
                item["repository"]["nameWithOwner"].lower(),
                -item["number"],
            )
        )
        lines += [
            f"### {bucket} ({len(selected)})",
            "",
            "| PR | Project | Stars | Next action |",
            "| :--- | :--- | ---: | :--- |",
        ]
        for item in selected:
            repo = item["repository"]["nameWithOwner"]
            title = escape_cell(item["title"])
            lines.append(
                f"| [#{item['number']}]({item['url']}) {title} | {repo} | {item['repository']['stargazerCount']:,} | {item['next_action']} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip()


def main():
    parser = argparse.ArgumentParser(description="Update profile open-source contributions.")
    parser.add_argument(
        "--todo",
        action="store_true",
        help="Print full PR follow-up board to stdout without modifying README.md",
    )
    args = parser.parse_args()

    items = fetch()
    if args.todo:
        print(render_private_todo(items))
        return

    original = README.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Expected one contributions block")
    before, rest = original.split(START)
    _, after = rest.split(END)
    updated = f"{before}{START}\n\n{render_public_merged(items)}\n\n{END}{after}"
    if updated != original:
        README.write_text(updated, encoding="utf-8")
        print("Updated contributions.")
    else:
        print("Contributions are up to date.")


if __name__ == "__main__":
    main()
