"""Refresh merged public external pull requests in the profile README.

Usage:
  python3 scripts/update_contributions.py          # Update README.md (Merged PRs only)
  python3 scripts/update_contributions.py --todo   # Print personal PR follow-up board to stdout only
"""
import argparse
from html import escape
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

USER = "lv-xiaoke"
README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- contributions:start -->"
END = "<!-- contributions:end -->"
SEARCH = f"author:{USER} is:pr is:public -user:{USER}"
MERGED_SEARCH = f"{SEARCH} is:merged"
FEATURED = ("stablyai/orca", "kubernetes/kubernetes", "farion1231/cc-switch", "rohitg00/agentmemory")
LABELS = {
    "stablyai/orca": "Orca",
    "kubernetes/kubernetes": "Kubernetes",
    "farion1231/cc-switch": "CC Switch",
    "rohitg00/agentmemory": "AgentMemory",
    "codexu/note-gen": "NoteGen",
    "gibbok/typescript-book": "TypeScript Book",
}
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


def fetch(query=SEARCH):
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
            if len(items) != data["issueCount"] or len({i["url"] for i in items}) != len(items):
                raise RuntimeError("Missing search results. Keeping the previous table.")
            return items
        next_cursor = data["pageInfo"]["endCursor"]
        if not next_cursor or next_cursor == cursor:
            raise RuntimeError("Search pagination stalled. Keeping the previous table.")
        cursor = next_cursor


def filter_external(items):
    external = []
    for item in items:
        repo = item.get("repository") or {}
        author = item.get("author") or {}
        name_with_owner = repo.get("nameWithOwner", "")
        owner = name_with_owner.split("/", 1)[0] if "/" in name_with_owner else ""
        if (
            repo.get("visibility") == "PUBLIC"
            and owner and owner.lower() != USER.lower()
            and author.get("login", "").lower() == USER.lower()
        ):
            external.append(item)
    return external


def escape_cell(text: str) -> str:
    # Treat PR titles as plain text, even when they contain HTML or Markdown.
    return re.sub(r"([\\|*&<>_~\x60\[\]!])", r"\\\1", " ".join(text.splitlines()).strip())


def pr_link(item):
    return f"[#{item['number']}]({item['url']})"


def render_public_merged(items) -> str:
    external = filter_external(items)
    merged = [item for item in external if item.get("mergedAt")]
    if not merged:
        raise RuntimeError("No merged external contributions found. Keeping the previous table.")

    # Anchor the overview to four projects; retain every merge in the full list.
    groups = {}
    for item in sorted(merged, key=lambda pr: (pr["mergedAt"], pr["number"]), reverse=True):
        groups.setdefault(item["repository"]["nameWithOwner"], []).append(item)
    priority = {name: rank for rank, name in enumerate(FEATURED)}
    projects = sorted(groups, key=lambda name: priority.get(name.lower(), len(priority)))
    search_url = "https://github.com/search?type=pullrequests&q=" + quote_plus(MERGED_SEARCH)
    pr_label = "merged PR" if len(merged) == 1 else "merged PRs"
    project_label = "project" if len(groups) == 1 else "projects"
    lines = [
        f"**[{len(merged)} {pr_label}]({search_url})** · **{len(groups)} {project_label}**",
        "",
        "<table>",
        '<thead><tr><th align="left" width="280">Project</th>'
        '<th align="left" width="410">PRs</th><th width="180">Status</th></tr></thead>',
        "<tbody>",
    ]
    for repo in projects[:4]:
        owner, name = repo.split("/", 1)
        avatar = f'<img src="https://github.com/{owner}.png?size=40" width="20" alt="" align="absmiddle">'
        label = LABELS.get(repo.lower(), name)
        project = f'<a href="https://github.com/{repo}">{avatar} <strong>{escape(label)}</strong></a>'
        prs = sorted(groups[repo], key=lambda pr: pr["number"], reverse=True)
        links = " &nbsp; ".join(f'<a href="{pr["url"]}">#{pr["number"]}</a>' for pr in prs[:2])
        if len(prs) > 2:
            query = quote_plus(f"author:{USER} is:pr is:merged")
            links += f' &nbsp; <a href="https://github.com/{repo}/pulls?q={query}">+{len(prs) - 2}</a>'
        lines.append(f'<tr><td>{project}</td><td>{links}</td><td align="center">'
                     '<img src="./assets/merged.svg" width="16" alt="" align="absmiddle"> Merged</td></tr>')

    lines += ["</tbody></table>", "", "<details>", "<summary>View all contributions</summary>"]
    for repo in projects:
        stars = groups[repo][0]["repository"]["stargazerCount"]
        lines += ["", f"**[{repo}](https://github.com/{repo})** · {stars:,} stars", ""]
        for pr in groups[repo]:
            lines.append(f"- {pr_link(pr)} {escape_cell(pr['title'])} · {pr['mergedAt'][:10]}")
    lines += ["", "</details>"]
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

    items = fetch(SEARCH if args.todo else MERGED_SEARCH)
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
