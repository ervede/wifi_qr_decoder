"""Move the Unreleased notes in CHANGELOG.md to a new version.

Usage: update_changelog.py v1.2.3 (run before the tag is created)
"""

from datetime import datetime, timezone
import os
from pathlib import Path
import subprocess
import sys

CHANGELOG = Path("CHANGELOG.md")
HEADING = "## Unreleased\n"


def commit_notes() -> str:
    """List the commits since the last tag, for when no notes were written."""

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], check=True, capture_output=True, text=True
        ).stdout.strip()

    last_tag = git("describe", "--tags", "--abbrev=0", "--match", "v*")
    subjects = git("log", "--no-merges", "--format=%s", f"{last_tag}..HEAD")
    lines = [
        f"- {subject}"
        for subject in subjects.splitlines()
        if not subject.startswith("Update manifest version to ")
    ]
    return "### Changed\n" + "\n".join(lines or ["- Maintenance release."])


def main(tag: str) -> None:
    text = CHANGELOG.read_text(encoding="utf-8")
    if HEADING not in text:
        sys.exit(f"{CHANGELOG} has no '{HEADING.strip()}' section")

    before, _, rest = text.partition(HEADING)
    notes, separator, older = rest.partition("\n## ")
    repository = os.environ.get("GITHUB_REPOSITORY", "ervede/wifi_qr_decoder")
    url = f"https://github.com/{repository}/releases/tag/{tag}"
    date = datetime.now(timezone.utc).date()

    CHANGELOG.write_text(
        f"{before}{HEADING}\n"
        f"## [{tag.removeprefix('v')}]({url}) - {date}\n\n"
        f"{notes.strip() or commit_notes()}\n"
        f"{separator}{older}",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main(sys.argv[1])
