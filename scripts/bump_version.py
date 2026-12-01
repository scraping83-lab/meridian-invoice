"""Bump the project version and prepend a changelog entry. Called by the release workflow."""

import argparse
import datetime
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def current_version(text):
    match = re.search(r'^version = "(\d+)\.(\d+)\.(\d+)"', text, re.M)
    if not match:
        raise SystemExit("version not found in pyproject.toml")
    return match.group(1), match.group(2), match.group(3)


def bump(version, label):
    major, minor, patch = (int(part) for part in version)
    if label == "major":
        return f"{major + 1}.0.0"
    if label == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True, help="release title, usually the merged pull request title")
    parser.add_argument("--label", default="patch", choices=["patch", "minor", "major"])
    parser.add_argument("--notes-file", default="/tmp/release_notes.md")
    args = parser.parse_args()

    pyproject = ROOT / "pyproject.toml"
    init = ROOT / "meridian_invoice" / "__init__.py"
    changelog = ROOT / "CHANGELOG.md"

    old_text = pyproject.read_text(encoding="utf-8")
    old = ".".join(current_version(old_text))
    new = bump(old.split("."), args.label)
    today = datetime.date.today().isoformat()

    pyproject.write_text(old_text.replace(f'version = "{old}"', f'version = "{new}"', 1), encoding="utf-8")
    init.write_text(init.read_text(encoding="utf-8").replace(f'__version__ = "{old}"', f'__version__ = "{new}"', 1), encoding="utf-8")

    text = changelog.read_text(encoding="utf-8")
    entry = f"## [{new}] - {today}\n\n### Changed\n- {args.title}\n\n"
    marker = text.index("## [")
    changelog.write_text(text[:marker] + entry + text[marker:], encoding="utf-8")

    section = changelog.read_text(encoding="utf-8").split(f"## [{new}]")[1]
    section = section.split("\n", 1)[1].split("## [")[0].strip()
    Path(args.notes_file).write_text(section + "\n", encoding="utf-8")
    print(new)


if __name__ == "__main__":
    main()
