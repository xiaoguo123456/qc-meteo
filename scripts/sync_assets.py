#!/usr/bin/env python3
"""Synchronize or verify repo-root mirrors against canonical files in qc_meteo/.

Canonical sources live inside ``qc_meteo/`` so they are packaged directly into
the ``qc-meteo`` PyPI distribution and consumed by downstream servers via
``qc_meteo.assets``. Repository mirrors (``bin/qc-meteo``, ``SKILL.md``,
``skills/qingchuan-meteo/SKILL.md``, ``install.sh``) are kept as real files so
raw GitHub URLs, Windows checkouts, and Agent Skill registries work reliably.

Usage:
    python3 scripts/sync_assets.py          # overwrite mirrors from canonical sources
    python3 scripts/sync_assets.py --check  # exit 1 if any mirror or version drifted
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# (canonical_relpath, mirror_relpath, executable)
MIRRORS: tuple[tuple[str, str, bool], ...] = (
    ("qc_meteo/cli.py", "bin/qc-meteo", True),
    ("qc_meteo/assets/SKILL.md", "SKILL.md", False),
    ("qc_meteo/assets/SKILL.md", "skills/qingchuan-meteo/SKILL.md", False),
    ("qc_meteo/assets/install.sh", "install.sh", True),
)


def _extract_version(path: Path, pattern: str) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise RuntimeError(f"Could not find version pattern in {path}")
    return match.group(1)


def collect_versions(root: Path = REPO_ROOT) -> dict[str, str]:
    server_data = json.loads((root / "server.json").read_text(encoding="utf-8"))
    return {
        "pyproject.toml": _extract_version(root / "pyproject.toml", r'^version\s*=\s*"([^"]+)"'),
        "qc_meteo/__init__.py": _extract_version(root / "qc_meteo/__init__.py", r'^__version__\s*=\s*"([^"]+)"'),
        "qc_meteo/cli.py": _extract_version(root / "qc_meteo/cli.py", r'^CLI_VERSION\s*=\s*"([^"]+)"'),
        "server.json": str(server_data.get("version", "")),
    }


def check_all(root: Path = REPO_ROOT) -> list[str]:
    problems: list[str] = []
    for src_rel, dst_rel, executable in MIRRORS:
        src = root / src_rel
        dst = root / dst_rel
        if not src.exists():
            problems.append(f"Missing canonical source: {src_rel}")
            continue
        if not dst.exists():
            problems.append(f"Missing mirror file: {dst_rel} (source: {src_rel})")
            continue
        if src.read_bytes() != dst.read_bytes():
            problems.append(f"Out of sync: {dst_rel} differs from canonical {src_rel}")
        if executable and os.name != "nt" and not os.access(dst, os.X_OK):
            problems.append(f"Missing executable permission (+x): {dst_rel}")

    versions = collect_versions(root)
    unique_versions = set(versions.values())
    if len(unique_versions) != 1 or "" in unique_versions:
        summary = ", ".join(f"{k}={v!r}" for k, v in versions.items())
        problems.append(f"Version mismatch across manifests: {summary}")
    return problems


def sync_all(root: Path = REPO_ROOT) -> list[str]:
    updated: list[str] = []
    for src_rel, dst_rel, executable in MIRRORS:
        src = root / src_rel
        dst = root / dst_rel
        data = src.read_bytes()
        dst.parent.mkdir(parents=True, exist_ok=True)
        changed = (not dst.exists()) or (dst.read_bytes() != data)
        if changed:
            dst.write_bytes(data)
            updated.append(dst_rel)
        if executable and os.name != "nt":
            mode = dst.stat().st_mode
            if not (mode & 0o111):
                os.chmod(dst, mode | 0o755)
                if dst_rel not in updated:
                    updated.append(dst_rel)
    return updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync or check qc-meteo mirror assets.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify mirrors and versions without modifying files.",
    )
    args = parser.parse_args(argv)

    if args.check:
        problems = check_all()
        if problems:
            for item in problems:
                print(f"ERROR: {item}", file=sys.stderr)
            print("Run `python3 scripts/sync_assets.py` to resync mirrors.", file=sys.stderr)
            return 1
        versions = collect_versions()
        ver = next(iter(versions.values()))
        print(f"OK: all {len(MIRRORS)} mirrors and {len(versions)} version declarations match (v{ver}).")
        return 0

    updated = sync_all()
    if updated:
        print("Synced mirrors: " + ", ".join(updated))
    else:
        print("All mirrors already up to date.")

    problems = check_all()
    if problems:
        for item in problems:
            print(f"ERROR: {item}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
