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
# Display name, local pixel-art icon and jewel colour. New projects work without artwork.
PROJECTS = {
    "stablyai/orca": ("Orca", "orca", "cyan"),
    "kubernetes/kubernetes": ("Kubernetes", "kubernetes", "blue"),
    "farion1231/cc-switch": ("CC Switch", "cc-switch", "purple"),
    "2dust/v2rayn": ("v2rayN", "v2rayn", "blue"),
    "ruvnet/ruflo": ("Ruflo", "ruflo", "cyan"),
    "cherryhq/cherry-studio": ("Cherry Studio", "cherry-studio", "rose"),
    "rohitg00/agentmemory": ("AgentMemory", "agentmemory", "green"),
    "monicahq/monica": ("Monica", "monica", "purple"),
    "wanshuiyin/auto-claude-code-research-in-sleep": ("ARIS", "aris", "indigo"),
    "darkroomengineering/lenis": ("Lenis", "lenis", "rose"),
    "rybbit-io/rybbit": ("Rybbit", "rybbit", "green"),
    "codexu/note-gen": ("NoteGen", "note-gen", "rose"),
    "gibbok/typescript-book": ("TypeScript Book", "typescript-book", "indigo"),
}
# Keep the full upstream title and merge date in the link tooltip.
CAPTIONS = {
    ("stablyai/orca", 76102): "Show disconnected hosts in the collapsed Bots bar.",
    ("stablyai/orca", 76101): "Hide the reorder indicator outside Manual sort.",
    ("stablyai/orca", 69864): "Prevent false /compact success for custom agents.",
    ("stablyai/orca", 69789): "Skip frame lookups when failed loads lack a frame ID.",
    ("farion1231/cc-switch", 11104): "Fill missing limits after a user types a model ID.",
    ("farion1231/cc-switch", 10732): "Export usage stats and request logs to Excel and CSV.",
    ("kubernetes/kubernetes", 145067): "Autoload kubeadm completions from the zsh fpath.",
    ("2dust/v2rayn", 10948): "Avoid zero-based IPv4 routes on macOS with Xray TUN exclusions.",
    ("2dust/v2rayn", 10922): "Keep local Mux settings when refreshing subscriptions.",
    ("ruvnet/ruflo", 5481): "Pin the federation runtime in plugin examples.",
    ("cherryhq/cherry-studio", 30738): "Keep dismissed slash menus closed while typing.",
    ("cherryhq/cherry-studio", 30724): "Fix NUL redirects in Windows Git Bash.",
    ("cherryhq/cherry-studio", 30720): "Show how to call the local gateway in Python.",
    ("cherryhq/cherry-studio", 30717): "Link to the archived V1 guides.",
    ("cherryhq/cherry-studio", 30723): "Keep AppImage URL handlers working after remounts.",
    ("rohitg00/agentmemory", 2086): "Exclude project coverage from automatic repairs.",
    ("monicahq/monica", 8463): "Require a return before marking a loaned item as sold.",
    ("wanshuiyin/auto-claude-code-research-in-sleep", 606): "Walk through writing a paper on Windows.",
    ("wanshuiyin/auto-claude-code-research-in-sleep", 605): "Link research wiki entries to their Markdown notes.",
    ("wanshuiyin/auto-claude-code-research-in-sleep", 604): "Show how to build wiki notes from local TeX and code.",
    ("wanshuiyin/auto-claude-code-research-in-sleep", 603): "Clarify how Feishu chats and workflow replies differ.",
    ("wanshuiyin/auto-claude-code-research-in-sleep", 575): "Report skipped Feishu notifications when the bridge is down.",
    ("darkroomengineering/lenis", 674): "Allow an undefined Lenis instance in the React context type.",
    ("rybbit-io/rybbit", 1431): "Remove a broken source map reference from the replay script.",
    ("codexu/note-gen", 1398): "Expand or collapse all headings in the outline.",
    ("gibbok/typescript-book", 321): "Sync three examples in the Chinese edition.",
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


def icon(name, width):
    return f'<img src="./assets/oss/{name}.svg" width="{width}" align="absmiddle" alt="">'


def pr_line(repo, pr):
    title = " ".join(pr["title"].split())
    caption = CAPTIONS.get((repo.lower(), pr["number"]), title)
    tooltip = escape(f'{title} · Merged {pr["mergedAt"][:10]}')
    return (f'<a href="{escape(pr["url"])}" title="{tooltip}">#{pr["number"]}</a> '
            f'{escape(caption)}')


def project_row(repo, prs):
    label, artwork, colour = PROJECTS.get(repo.lower(), (repo.split("/")[1], "repo", "green"))
    # GitHub strips <wbr>. Use optional line breaks for narrow screens.
    display = {
        "Kubernetes": "Kuber&#8203;netes",
        "AgentMemory": "Agent&#8203;Memory",
        "TypeScript Book": "Type&#8203;Script Book",
    }.get(label, escape(label))
    url = f"https://github.com/{repo}"
    project = f'<a href="{url}">{icon(artwork, 32)} {display}</a>'
    stars = f'{prs[0]["repository"]["stargazerCount"]:,}'
    count = len(prs)
    # Bound the decorative strip, never the links or the actual count.
    gems = icon(f"gem-{colour}", 18 if count == 1 else 14) * min(count, 6)
    status = (f'<strong>{count} {"PR" if count == 1 else "PRs"}</strong> {gems} '
              '<img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged')
    entries = [pr_line(repo, pr) for pr in prs]
    preview = f'{status}<br>{entries[0]}'
    if count == 1:
        content = preview
    else:
        # Keep the first PR visible even when the rest of the project is collapsed.
        content = (f'<details open><summary>{preview}</summary>'
                   + '<br>'.join(entries[1:]) + '</details>')
    return (f'<tr>\n<td>{project}</td>\n'
            f'<td align="right">{icon("star", 18)} {stars}</td>\n'
            f'<td>{content}</td>\n</tr>')


def render_public_merged(items) -> str:
    external = filter_external(items)
    merged = [item for item in external if item.get("mergedAt")]
    if not merged:
        raise RuntimeError("No merged external contributions found. Keeping the previous table.")

    groups = {}
    for item in sorted(merged, key=lambda pr: (pr["mergedAt"], pr["number"]), reverse=True):
        groups.setdefault(item["repository"]["nameWithOwner"], []).append(item)
    projects = sorted(groups, key=lambda name: (
        -groups[name][0]["repository"]["stargazerCount"], name.lower()
    ))
    search_url = "https://github.com/search?type=pullrequests&q=" + quote_plus(MERGED_SEARCH)
    pr_label = "merged PR" if len(merged) == 1 else "merged PRs"
    project_label = "project" if len(groups) == 1 else "projects"
    lines = [
        '<p align="center">',
        f'  <a href="{escape(search_url)}"><strong>{len(merged)} {pr_label}</strong></a>'
        f' · {len(groups)} {project_label} · <a href="https://github.com/{USER}?tab=repositories">Repositories</a>',
        '</p>',
        "",
        '## <a name="open-source-contributions"></a>' + icon("chest", 34) + 'Open source',
        "",
        "<table>",
        '<thead><tr><th align="left" width="230">Project</th>'
        '<th align="right" width="148">Stars</th>'
        '<th align="left" width="562">Pull requests &amp; status</th></tr></thead>',
        "<tbody>",
        *(project_row(repo, groups[repo]) for repo in projects),
        "</tbody></table>",
    ]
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
