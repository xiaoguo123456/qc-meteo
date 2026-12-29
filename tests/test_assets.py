from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import qc_meteo
from qc_meteo import assets, cli

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestAssetsRendering(unittest.TestCase):
    def test_render_cli_script_default_and_custom_origin(self):
        default_src = assets.render_cli_script()
        self.assertIn(f'DEFAULT_BASE_URL = "{assets.DEFAULT_BASE_URL}"', default_src)
        self.assertIn("def run_mcp_stdio(", default_src)

        custom_src = assets.render_cli_script("https://meteo.example.com/")
        self.assertIn('DEFAULT_BASE_URL = "https://meteo.example.com"', custom_src)
        self.assertNotIn('DEFAULT_BASE_URL = "https://meteo.weishenai.cn"', custom_src)
        compile(custom_src, "qc-meteo", "exec")

        blank_src = assets.render_cli_script("   ")
        self.assertEqual(blank_src, default_src)

    def test_rendered_cli_runs_standalone_without_package(self):
        rendered = assets.render_cli_script("https://meteo.example.com")
        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = Path(tmpdir) / "qc-meteo"
            script_path.write_text(rendered, encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
            proc = subprocess.run(
                [sys.executable, str(script_path), "--version"],
                cwd=tmpdir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertEqual(proc.stdout.strip(), f"qc-meteo {qc_meteo.__version__}")

    def test_render_install_sh_origin_and_posix_syntax(self):
        rendered = assets.render_install_sh("https://meteo.example.com/")
        self.assertIn("BASE_URL='https://meteo.example.com'", rendered)
        self.assertIn("${BASE_URL}/api/v1/cli/qc-meteo", rendered)
        self.assertIn("${BASE_URL}/api/v1/cli/SKILL.md", rendered)
        self.assertIn(".agents/skills/qingchuan-meteo", rendered)

        if os.name != "nt":
            proc = subprocess.run(
                ["sh", "-n"],
                input=rendered,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

    def test_render_skill_md_origin_substitution(self):
        default_md = assets.render_skill_md()
        self.assertIn("name: qingchuan-meteo", default_md)
        self.assertIn("https://meteo.weishenai.cn/api/v1/cli/install.sh", default_md)

        custom_md = assets.render_skill_md("https://meteo.example.com/")
        self.assertIn("https://meteo.example.com/api/v1/cli/install.sh", custom_md)
        self.assertIn("https://meteo.example.com/api/v1/meteo/forecast", custom_md)
        self.assertNotIn("https://meteo.weishenai.cn", custom_md)

    def test_rejects_unsafe_base_url(self):
        for bad in (
            "https://example.com'; rm -rf / #",
            'https://example.com"\nprint(1)',
            "https://example.com/$(whoami)",
            "https://example.com with spaces",
        ):
            with self.assertRaises(ValueError):
                assets.render_cli_script(bad)
            with self.assertRaises(ValueError):
                assets.render_install_sh(bad)
            with self.assertRaises(ValueError):
                assets.render_skill_md(bad)


class TestRepositoryMirrorsAndVersions(unittest.TestCase):
    @unittest.skipUnless((REPO_ROOT / "pyproject.toml").exists(), "Only runs in repository checkout")
    def test_mirrors_match_canonical_sources(self):
        mirrors = [
            ("qc_meteo/cli.py", "bin/qc-meteo", True),
            ("qc_meteo/assets/SKILL.md", "SKILL.md", False),
            ("qc_meteo/assets/SKILL.md", "skills/qingchuan-meteo/SKILL.md", False),
            ("qc_meteo/assets/install.sh", "install.sh", True),
        ]
        for src_rel, dst_rel, executable in mirrors:
            src = REPO_ROOT / src_rel
            dst = REPO_ROOT / dst_rel
            self.assertTrue(src.exists(), f"Missing canonical source: {src_rel}")
            self.assertTrue(dst.exists(), f"Missing mirror: {dst_rel}")
            self.assertEqual(
                dst.read_bytes(),
                src.read_bytes(),
                f"{dst_rel} drifted from canonical {src_rel}; run `python3 scripts/sync_assets.py`",
            )
            if executable and os.name != "nt":
                self.assertTrue(os.access(dst, os.X_OK), f"{dst_rel} must be executable")

    @unittest.skipUnless((REPO_ROOT / "pyproject.toml").exists(), "Only runs in repository checkout")
    def test_versions_aligned(self):
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.MULTILINE)
        self.assertIsNotNone(match)
        pyproject_version = match.group(1)

        server_json = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(qc_meteo.__version__, pyproject_version)
        self.assertEqual(cli.CLI_VERSION, pyproject_version)
        self.assertEqual(server_json["version"], pyproject_version)


if __name__ == "__main__":
    unittest.main()
