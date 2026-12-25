#!/usr/bin/env python3
"""Zero-dependency stdio MCP proxy entrypoint for Qingchuan Meteo (qc-meteo)."""
from __future__ import annotations

import argparse
import os
import sys

from qc_meteo.cli import DEFAULT_BASE_URL, DEFAULT_MCP_PATH, _load_cfg, run_mcp_stdio


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m qc_meteo.mcp_stdio",
        description="Qingchuan Meteo zero-dependency stdio MCP proxy (forwards to Streamable HTTP /api/mcp)",
    )
    parser.add_argument(
        "--url",
        default=None,
        help=f"Remote MCP endpoint URL (default: {DEFAULT_BASE_URL}{DEFAULT_MCP_PATH})",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help=f"Override Qingchuan Meteo base URL (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="Optional Bearer API token (defaults to QINGCHUAN_API_KEY / QC_METEO_API_KEY / local config)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=45,
        help="Upstream HTTP timeout in seconds (default: 45)",
    )
    args = parser.parse_args(argv)

    cfg = _load_cfg()
    base = (args.base_url or os.getenv("QINGCHUAN_BASE_URL") or cfg.get("base_url") or DEFAULT_BASE_URL).rstrip("/")
    mcp_url = args.url or os.getenv("QINGCHUAN_MCP_URL") or f"{base}{DEFAULT_MCP_PATH}"
    token = (
        args.token
        or os.getenv("QINGCHUAN_API_KEY")
        or os.getenv("QC_METEO_API_KEY")
        or cfg.get("token")
        or ""
    )
    return run_mcp_stdio(mcp_url, token, timeout=args.timeout)


if __name__ == "__main__":
    sys.exit(main())
