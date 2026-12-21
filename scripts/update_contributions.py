"""Refresh public, external pull requests in the profile README."""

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
        number title state isDraft mergedAt updatedAt
        url
        reviewDecision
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
    items = []
    cursor = None
    while True:
        page = ["-f", f"cursor={cursor}"] if cursor else []
        result = json.loads(subprocess.check_output(args + page))
        if result.get("errors"):
            raise RuntimeError("GitHub returned an incomplete response")
        data = result["data"]["search"]
        items.extend(data["nodes"])
        if not data["pageInfo"]["hasNextPage"]:
            if len(items) != data["issueCount"]:
                raise RuntimeError("Missing search results. Keeping the previous tables.")
            return items
        cursor = data["pageInfo"]["endCursor"]


def classify(item):
    if item["mergedAt"]:
        return "成果记录", "已合并，保留为贡献记录。"
    if item["state"] == "CLOSED":
        return "待你处理", "查看关闭原因，决定修复后重提还是归档。"
    rollup = item.get("statusCheckRollup") or {}\n    checks = rollup.get("state")
    if checks in {"FAILURE", "ERROR"}:
        return "待你处理", "修复失败检查后推送更新。"
    if checks in {None, "EXPECTED", "PENDING"}:
        return "待你处理", "确认 CI 或检查状态，必要时补充测试。"
    return "等待维护者处理", "等待维护者审查，数日无回应后礼貌跟进。"


def render(items):
    external = []
    for item in items:
        repo = item["repository"]
        owner = repo["nameWithOwner"].split("/", 1)[0]
        if (repo["visibility"] == "PUBLIC"
                and owner.lower() != USER
                and item["author"]["login"].lower() == USER):
            item["bucket"], item["next_action"] = classify(item)
            external.append(item)
    if not external:
        raise RuntimeError("No external contributions found. Keeping the previous tables.")

    sections = [("待你处理", "需要你修复、确认或决定是否重提的 PR"),
                ("等待维护者处理", "检查通过并等待项目维护者审查的 PR"),
                ("成果记录", "已经合并的外部项目贡献")]
    lines = []
    for bucket, description in sections:
        lines.append(f"### {bucket}")
        lines.append("")
        lines.append(f"{description}。")
        lines.append("")
        lines.append("| PR | Project | Stars | Status | Next action |")
        lines.append("| :--- | :--- | ---: | :--- | :--- |")
        selected = [item for item in external if item["bucket"] == bucket]
        selected.sort(key=lambda item: (-item["repository"]["stargazerCount"],
                                        item["repository"]["nameWithOwner"].lower(),
                                        -item["number"]))
        for item in selected:
            repo = item["repository"]["nameWithOwner"]
            repo_url = f"https://github.com/{repo}"
            status = "已合并" if item["mergedAt"] else ("开放中" if item["state"] == "OPEN" else "已关闭，未合并")
            if item["isDraft"]:
                status += "（Draft）"
            lines.append(
                f"| [#{item['number']}]({item['url']}) {item['title']} | "
                f"[{repo}]({repo_url}) | {item['repository']['stargazerCount']:,} | "
                f"{status} | {item['next_action']} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip()


if __name__ == "__main__":
    original = README.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Expected one contributions block")
    before, rest = original.split(START)
    _, after = rest.split(END)
    table = render(fetch())
    updated = f"{before}{START}\n\n{table}\n\n{END}{after}"
    if updated != original:
        README.write_text(updated, encoding="utf-8")
        print("Updated contributions.")
    else:
        print("Contributions are up to date.")