#!/usr/bin/env python3
"""Plan and publish this repository's skills to skills-hub.ai.

Default mode is a dry run: it validates each SKILL.md, lists what would upload,
and reports whether the slug already exists. Nothing is uploaded.

  python3 scripts/publish_all.py                  # plan only
  python3 scripts/publish_all.py --write-categories
  python3 scripts/publish_all.py --publish        # new skills only
  python3 scripts/publish_all.py --only md-to-twitter --publish
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

CLI = ["npx", "-y", "@skills-hub-ai/cli"]
REPO_URL = "https://github.com/j3ffyang/ai-thoughts"
ROOT = Path(__file__).resolve().parents[4]
SKILLS = ROOT / ".opencode" / "skills"
CATEGORIES = Path(__file__).resolve().parents[1] / "reference" / "categories.json"


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(CLI + args, capture_output=True, text=True, cwd=ROOT)


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def skill_dirs() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir()
                  if p.is_dir() and (p / "SKILL.md").is_file())


def dry_run(folder: Path) -> dict:
    proc = run(["publish", str(folder), "--dry-run",
                "--github-repo", REPO_URL, "--visibility", "public"])
    out = proc.stdout + proc.stderr
    result = {"ok": proc.returncode == 0, "slug": None, "version": None,
              "files": None, "warnings": [], "error": None}
    m = re.search(r"Dry run for (\S+) v([^\s:]+)", out)
    if m:
        result["slug"], result["version"] = m.group(1), m.group(2)
    m = re.search(r"Files:\s+(.+)", out)
    if m:
        result["files"] = m.group(1).strip()
    result["warnings"] = [l.strip() for l in out.splitlines() if "Warning:" in l]
    if not result["ok"]:
        result["error"] = next((l.strip() for l in out.splitlines()
                                if l.strip() and not l.startswith("npm")), "failed")
    return result


def exists(slug: str) -> bool:
    return run(["info", slug]).returncode == 0


def auth_ok(attempts: int = 3) -> bool:
    """whoami flaps during a registry incident; retry before blaming the login."""
    for attempt in range(attempts):
        if run(["whoami"]).returncode == 0:
            return True
        if attempt < attempts - 1:
            time.sleep(3)
    return False


def publish(folder: Path) -> subprocess.CompletedProcess[str]:
    return run(["publish", str(folder), "--visibility", "public",
                "--github-repo", REPO_URL])


def add_category(path: Path, category: str) -> bool:
    text = path.read_text(encoding="utf-8")
    if re.search(r"^category:", text, re.M):
        return False
    match = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not match:
        return False
    head = match.group(1)
    if re.search(r"^name:", head, re.M):
        head = re.sub(r"^(name:.*)$", r"\1\ncategory: " + category, head, count=1, flags=re.M)
    else:
        head = f"category: {category}\n" + head
    path.write_text(text[:match.start(1)] + head + text[match.end(1):], encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", default="", help="comma-separated skill folders")
    ap.add_argument("--publish", action="store_true", help="publish new skills")
    ap.add_argument("--write-categories", action="store_true",
                    help="add the category from reference/categories.json where missing")
    args = ap.parse_args(argv)

    folders = skill_dirs()
    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        folders = [f for f in folders if f.name in wanted]
        if not folders:
            print(f"no such skill: {args.only}", file=sys.stderr)
            return 1

    if args.write_categories:
        mapping = json.loads(CATEGORIES.read_text(encoding="utf-8"))
        changed = []
        for folder in folders:
            category = mapping.get(folder.name)
            if category and add_category(folder / "SKILL.md", category):
                changed.append(f"{folder.name}: {category}")
        print(f"categories added: {len(changed)}")
        for line in changed:
            print(f"  {line}")
        return 0

    if args.publish and not auth_ok():
        print("error: not signed in, or skills-hub is having trouble. Check `npx -y @skills-hub-ai/cli whoami`",
              file=sys.stderr)
        return 1

    rows = []
    failed = False
    for folder in folders:
        fields = frontmatter(folder / "SKILL.md")
        name = fields.get("name") or folder.name
        category = fields.get("category")
        if not category:
            rows.append((folder.name, name, "MISSING", "-", "-", "category required"))
            failed = True
            continue
        plan = dry_run(folder)
        if not plan["ok"]:
            rows.append((folder.name, name, category, "-", "-", plan["error"] or "dry-run failed"))
            failed = True
            continue
        state = "existing" if exists(plan["slug"] or name) else "new"
        rows.append((folder.name, name, category, plan["version"] or "?",
                     plan["files"] or "?", state))
        for warning in plan["warnings"]:
            rows.append((folder.name, "", "", "", "", warning))

    width = max((len(r[0]) for r in rows), default=10) + 2
    print(f"{'folder':<{width}}{'category':<10}{'version':<9}{'state':<9}files")
    for folder, name, category, version, files, state in rows:
        if category == "MISSING":
            print(f"{folder:<{width}}{'MISSING':<10}{'-':<9}{'-':<9}category required")
        elif not name:
            print(f"{folder:<{width}}{'':<10}{'':<9}{'':<9}{state}")
        else:
            print(f"{folder:<{width}}{category:<10}{version:<9}{state:<9}{files}")

    if args.publish:
        published = skipped = 0
        for folder in folders:
            fields = frontmatter(folder / "SKILL.md")
            name = fields.get("name") or folder.name
            if not fields.get("category"):
                print(f"skip {folder.name}: category required", file=sys.stderr)
                continue
            if exists(name):
                print(f"skip {folder.name}: {name} already exists — decide version case by case")
                skipped += 1
                continue
            proc = publish(folder)
            if proc.returncode != 0 and "having trouble" in (proc.stderr + proc.stdout):
                time.sleep(5)
                proc = publish(folder)
            if proc.returncode != 0:
                print(f"failed {folder.name}: {(proc.stderr or proc.stdout).strip()}", file=sys.stderr)
                return 1
            print(f"published {folder.name} as {name}")
            published += 1
        print(f"published {published}, skipped {skipped}")

    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
