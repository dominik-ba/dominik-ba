"""Write the latest release of each chart into README.md between the markers."""
import json
import re
import subprocess
from pathlib import Path

OWNER = "dominik-ba"
REPOS = ["helm-paperless-ngx", "helm-home-assistant"]
START, END = "<!-- releases:start -->", "<!-- releases:end -->"


def latest_release(repo):
    out = subprocess.run(
        ["gh", "api", f"repos/{OWNER}/{repo}/releases/latest"],
        check=True, capture_output=True, text=True,
    ).stdout
    return json.loads(out)


def main():
    releases = [(repo, latest_release(repo)) for repo in REPOS]
    releases.sort(key=lambda item: item[1]["published_at"], reverse=True)
    lines = [
        f"- [{repo} {r['tag_name']}]({r['html_url']}) ({r['published_at'][:10]})"
        for repo, r in releases
    ]
    readme = Path("README.md")
    text = readme.read_text(encoding="utf-8")
    block = "\n".join([START, *lines, END])
    pattern = re.compile(f"{re.escape(START)}.*?{re.escape(END)}", re.DOTALL)
    new_text, count = pattern.subn(lambda _: block, text)
    if count != 1:
        raise SystemExit("release markers not found in README.md")
    readme.write_text(new_text, encoding="utf-8")


if __name__ == "__main__":
    main()
