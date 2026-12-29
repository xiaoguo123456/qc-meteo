"""Canonical asset renderers for qc-meteo CLI, install.sh, and SKILL.md.

Downstream servers (such as meteo_platform) can depend on the ``qc-meteo``
package and delegate ``/api/v1/cli/*`` responses to these helpers instead of
maintaining duplicated copies of the CLI script, installer, or SKILL.md.
"""
from __future__ import annotations

import importlib.resources as _resources
import json

DEFAULT_BASE_URL = "https://meteo.weishenai.cn"
_CLI_BASE_URL_ANCHOR = f'DEFAULT_BASE_URL = "{DEFAULT_BASE_URL}"'
_FORBIDDEN_URL_CHARS = frozenset("\r\n\t '\"`$;|&\\")


def _normalize_base_url(base_url: str | None) -> str:
    clean = (base_url or "").strip().rstrip("/")
    if not clean:
        return DEFAULT_BASE_URL
    if any(ch in _FORBIDDEN_URL_CHARS for ch in clean):
        raise ValueError(f"Invalid base_url: {base_url!r}")
    return clean


def _read_package_text(package: str, filename: str) -> str:
    if hasattr(_resources, "files"):
        return _resources.files(package).joinpath(filename).read_text(encoding="utf-8")
    return _resources.read_text(package, filename, encoding="utf-8")


def render_cli_script(base_url: str = DEFAULT_BASE_URL) -> str:
    """Render the standalone zero-dependency qc-meteo CLI script for *base_url*."""
    clean = _normalize_base_url(base_url)
    raw = _read_package_text("qc_meteo", "cli.py")
    if _CLI_BASE_URL_ANCHOR not in raw:
        raise RuntimeError(f"Expected anchor {_CLI_BASE_URL_ANCHOR!r} not found in qc_meteo/cli.py")
    return raw.replace(_CLI_BASE_URL_ANCHOR, f"DEFAULT_BASE_URL = {json.dumps(clean)}", 1)


def render_install_sh(base_url: str = DEFAULT_BASE_URL) -> str:
    """Render the POSIX one-line installer script for *base_url*."""
    clean = _normalize_base_url(base_url)
    raw = _read_package_text("qc_meteo.assets", "install.sh")
    if DEFAULT_BASE_URL not in raw:
        raise RuntimeError(f"Expected default base URL {DEFAULT_BASE_URL!r} not found in install.sh")
    return raw.replace(DEFAULT_BASE_URL, clean)


def render_skill_md(base_url: str = DEFAULT_BASE_URL) -> str:
    """Render the AI Agent SKILL.md document for *base_url*."""
    clean = _normalize_base_url(base_url)
    raw = _read_package_text("qc_meteo.assets", "SKILL.md")
    if DEFAULT_BASE_URL not in raw:
        raise RuntimeError(f"Expected default base URL {DEFAULT_BASE_URL!r} not found in SKILL.md")
    return raw.replace(DEFAULT_BASE_URL, clean)


__all__ = [
    "DEFAULT_BASE_URL",
    "render_cli_script",
    "render_install_sh",
    "render_skill_md",
]
