"""Refresh the public, external pull requests in the profile README."""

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
        number mergedAt
        repository { nameWithOwner visibility stargazerCount }
      }
    }
  }
}
"""


def fetch():
    query = f"author:{USER} is:pr is:merged is:public -user:{USER}"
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
            if not items or len(items) != data["issueCount"]:
                raise RuntimeError("Missing search results. Keeping the previous table.")
            return items
        cursor = data["pageInfo"]["endCursor"]


def render(items):
    projects = {}
    for item in items:
        repo = item["repository"]
        full_name = repo["nameWithOwner"]
        owner, _ = full_name.split("/")
        if (repo["visibility"] != "PUBLIC" or owner.lower() == USER
                or not item["mergedAt"] or item["author"]["login"].lower() != USER):
            continue
        stars, numbers = projects.setdefault(full_name, (repo["stargazerCount"], set()))
        numbers.add(item["number"])
    if not projects:
        raise RuntimeError("No external contributions found. Keeping the previous table.")

    rows = ["| Project | Stars | Merged | PRs |", "| :--- | ---: | ---: | :--- |"]
    for full_name in sorted(projects, key=lambda key: (-projects[key][0], key.lower())):
        stars, numbers = projects[full_name]
        url = f"https://github.com/{full_name}"
        label = "Orca" if full_name.lower() == "stablyai/orca" else full_name.split("/")[1]
        merged = f"{url}/pulls?q=is%3Apr+is%3Amerged+author%3A{USER}"
        links = ", ".join(f"[#{n}]({url}/pull/{n})" for n in sorted(numbers, reverse=True))
        rows.append(f"| [{label}]({url}) | {stars:,} | [{len(numbers)}]({merged}) | {links} |")
    return "\n".join(rows)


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
