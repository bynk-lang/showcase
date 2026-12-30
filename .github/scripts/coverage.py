#!/usr/bin/env python3
"""Check .github/coverage.toml, which says what shows each experimental feature.

Always checks the list against the projects: a project that a feature names must
exist and allow it, and a feature that a project allows must be listed there.

With `--surface FILE`, a release's `design/surface.txt`, it checks the list
against that release instead, and prints a report in Markdown when a feature is
missing or no longer experimental.

Exits 0 when all is well and 1 when it has something to say.
"""

import argparse
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_list() -> dict[str, dict]:
    return tomllib.loads((ROOT / ".github/coverage.toml").read_text())


def allowed_by_project() -> dict[str, set[str]]:
    found = {}
    for toml in sorted(ROOT.glob("*/bynk.toml")):
        config = tomllib.loads(toml.read_text())
        found[toml.parent.name] = set(config.get("unstable", {}).get("allow", []))
    return found


def check_projects(listed: dict[str, dict]) -> list[str]:
    problems = []
    allowed = allowed_by_project()
    projects = listed["projects"]

    seen: dict[str, str] = {}
    for section, entries in listed.items():
        for feature in entries:
            if feature in seen:
                problems.append(f"{feature} is under both [{seen[feature]}] and [{section}]")
            seen[feature] = section

    for feature, names in projects.items():
        for name in names:
            if name not in allowed:
                problems.append(f"{feature} names `{name}`, which isn't a project")
            elif feature not in allowed[name]:
                problems.append(f"{feature} names `{name}`, whose bynk.toml doesn't allow it")
    for name, features in allowed.items():
        for feature in sorted(features):
            if name not in projects.get(feature, []):
                problems.append(f"`{name}` allows {feature}, but isn't listed for it")
    return problems


def experimental(surface: Path) -> set[str]:
    names = set()
    for line in surface.read_text().splitlines():
        words = line.split()
        if len(words) >= 2 and words[0] == "experimental":
            names.add(words[1])
    return names


def report(listed: dict[str, dict], names: set[str]) -> str:
    known = {feature for entries in listed.values() for feature in entries}
    missing = sorted(names - known)
    gone = sorted(known - names)
    parts = []
    if missing:
        parts.append(
            "These experimental features have no line in `.github/coverage.toml`. Each one "
            "needs a project that shows it, or a reason why it has none:\n\n"
            + "\n".join(f"- [ ] `{name}`" for name in missing)
        )
    if gone:
        parts.append(
            "These are listed, but the release no longer has them as experimental. Take "
            "them off the list. If one became stable, take the opt-in and the word "
            "\"experimental\" out of its project too:\n\n"
            + "\n".join(f"- [ ] `{name}`" for name in gone)
        )
    return "\n\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--surface", type=Path, help="a release's design/surface.txt")
    args = parser.parse_args()
    listed = load_list()

    if args.surface is None:
        problems = check_projects(listed)
        for problem in problems:
            print(f"coverage: {problem}", file=sys.stderr)
        return 1 if problems else 0

    names = experimental(args.surface)
    if not names:
        print("coverage: the surface lists no experimental feature at all", file=sys.stderr)
        return 2
    text = report(listed, names)
    if text:
        print(text)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
