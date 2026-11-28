#!/usr/bin/env python3
"""Publish skills in .opencode/skills/ to ClawHub via the pinned ClawHub CLI.

Run from the repo root inside GitHub Actions. The workflow sets up:
    <workspace>/clawhub-source/...  openclaw/clawhub checkout (ref: v0.23.3)
    CLAWHUB_CONFIG_PATH             config file with registry + token (real publish only)

The CLI returns one of five statuses — unchanged, would-publish, submitted,
published, pending-publication. All five mean the run succeeded; anything else
is a real failure. (The upstream skill-publish workflow only maps three of the
five, so a successful async publish shows up as a false failure there.)

Usage:
    python scripts/clawhub_publish.py --skill md-to-medium --dry-run
    python scripts/clawhub_publish.py --skill md-to-medium
    python scripts/clawhub_publish.py --all --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

SKILLS_ROOT = ".opencode/skills"
SITE = "https://clawhub.ai"
REGISTRY = "https://clawhub.ai"
OK_STATUSES = {"unchanged", "would-publish", "submitted", "published", "pending-publication"}

# Slugs blocked in ClawHub's moderation queue. The upload reserved a version, but
# the skill is not public, so the resolve endpoint returns 404. The CLI then
# derives 1.0.0 again and the registry rejects it with "Version 1.0.0 already
# exists" — forever, until a moderator approves or the record is removed.
# A run that hits this exact condition is not a regression, so it is reported as
# pending-moderation instead of failing the job. Delete an entry once the skill
# is public; anything else on the slug still fails loudly.
# Empty since 2026-11-19: medical-record-review became public (v1.5.3), so its
# entry was removed. Keep the mechanism for the next skill that gets parked.
KNOWN_PENDING = {}


def select_targets(root: Path, skill: str | None) -> list[Path]:
    targets = sorted(
        (p for p in root.iterdir() if not p.is_symlink() and p.is_dir() and (p / "SKILL.md").is_file()),
        key=lambda p: p.name.lower(),
    )
    if skill is not None:
        targets = [p for p in targets if p.name == skill]
    if not targets:
        raise ValueError(f"No matching skill: {skill or root}")
    return targets


def registry_skill(slug: str) -> dict:
    try:
        with urlopen(f"{REGISTRY}/api/v1/skills/{slug}", timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return {}
        raise


def verify_release(slug: str, version: str, owner: str) -> str:
    """Retry visibility checks, never the upload."""
    for attempt in range(4):
        try:
            data = registry_skill(slug)
        except (URLError, TimeoutError, ValueError):
            data = {}
        actual_owner = (data.get("owner") or {}).get("handle")
        if actual_owner and actual_owner != owner:
            return "owner-mismatch"
        if actual_owner == owner and (data.get("latestVersion") or {}).get("version") == version:
            return "verified"
        if attempt < 3:
            time.sleep(10)
    return "verification-pending"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="preview without publishing")
    scope = ap.add_mutually_exclusive_group(required=True)
    scope.add_argument("--skill", help="publish one exact skill folder name")
    scope.add_argument("--all", action="store_true", help="explicitly select all skills")
    args = ap.parse_args()

    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve()
    try:
        targets = select_targets(workspace / SKILLS_ROOT, args.skill)
    except ValueError as exc:
        ap.error(str(exc))
    cli_entry = workspace / "clawhub-source" / "packages" / "clawhub" / "src" / "cli.ts"
    if not cli_entry.is_file():
        print(f"Missing ClawHub CLI entrypoint at {cli_entry}", file=sys.stderr)
        return 1

    source_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=workspace, text=True).strip()
    source_repo = os.environ["SOURCE_REPOSITORY"]
    source_ref = os.environ["SOURCE_REF"]
    expected_commit = os.environ.get("SOURCE_COMMIT")
    if expected_commit and source_commit != expected_commit:
        ap.error("Checkout does not match SOURCE_COMMIT")
    if source_repo != "j3ffyang/ai-thoughts":
        ap.error("Only j3ffyang/ai-thoughts may publish this skill set")

    ok, pending, failed = [], [], []
    for target in targets:
        try:
            current = registry_skill(target.name)
        except (URLError, TimeoutError, ValueError) as exc:
            failed.append({"slug": target.name, "status": "registry-error", "message": str(exc)})
            continue
        if (current.get("owner") or {}).get("handle") not in (None, "j3ffyang"):
            failed.append({"slug": target.name, "status": "owner-mismatch"})
            continue
        rel = target.relative_to(workspace).as_posix()
        cmd = [
            "bun",
            str(cli_entry),
            "--workdir", str(workspace),
            "--site", SITE,
            "--registry", REGISTRY,
            "skill", "publish", rel,
            "--json",
            "--tags", "latest",
            "--source-repo", source_repo,
            "--source-commit", source_commit,
            "--source-ref", source_ref,
            "--source-path", rel,
        ]
        if args.dry_run:
            cmd.append("--dry-run")
        completed = subprocess.run(cmd, cwd=workspace, capture_output=True, text=True)
        if completed.returncode != 0:
            message = completed.stderr.strip() or completed.stdout.strip() or f"exit {completed.returncode}"
            if target.name in KNOWN_PENDING and "already exists" in message:
                pending.append(
                    {
                        "slug": target.name,
                        "status": "pending-moderation",
                        "message": KNOWN_PENDING[target.name],
                    }
                )
                continue
            failed.append({"slug": target.name, "status": "cli-error", "message": message})
            continue
        try:
            result = json.loads(completed.stdout)
            status = result.get("status")
            entry = {
                "slug": target.name,
                "status": status,
                "currentVersion": (current.get("latestVersion") or {}).get("version"),
                "proposedVersion": result.get("version"),
            }
            if status in OK_STATUSES:
                if args.dry_run:
                    ok.append(entry)
                elif not result.get("version"):
                    failed.append({**entry, "status": "missing-version"})
                else:
                    verification = verify_release(target.name, result["version"], "j3ffyang")
                    entry["verification"] = verification
                    if verification == "verified":
                        ok.append(entry)
                    elif verification == "owner-mismatch":
                        failed.append(entry)
                    else:
                        pending.append(entry)
            else:
                failed.append({"slug": target.name, "status": status, "message": f"Unknown publish status: {status}"})
        except (json.JSONDecodeError, AttributeError, TypeError) as exc:
            failed.append({"slug": target.name, "status": "invalid-output", "message": f"Invalid publish output: {exc}"})

    print(
        json.dumps(
            {"dryRun": args.dry_run, "sourceCommit": source_commit,
             "scope": args.skill or "all", "ok": ok, "pending": pending, "failed": failed},
            indent=2,
        )
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
