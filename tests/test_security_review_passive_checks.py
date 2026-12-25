"""Unit tests for .agents/skills/security-review/scripts/run_passive_checks.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = (
    REPO_ROOT
    / ".agents"
    / "skills"
    / "security-review"
    / "scripts"
    / "run_passive_checks.py"
)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestSecurityReviewPassiveChecks(unittest.TestCase):
    def test_clean_directory_returns_zero_in_text_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text(
                "import os\n"
                "import yaml\n"
                "API_KEY = os.environ.get('API_KEY')\n"
                "data = yaml.safe_load('a: 1')\n",
                encoding="utf-8",
            )

            text_proc = run_cli("--target", str(root), "--skip-external", "--format", "text")
            self.assertEqual(text_proc.returncode, 0, msg=text_proc.stderr)
            self.assertIn("No findings detected", text_proc.stdout)

            json_proc = run_cli("--target", str(root), "--skip-external", "--format", "json")
            self.assertEqual(json_proc.returncode, 0, msg=json_proc.stderr)
            payload = json.loads(json_proc.stdout)
            self.assertEqual(payload["summary"]["total_findings"], 0)
            self.assertEqual(payload["summary"]["files_scanned"], 1)
            self.assertEqual(payload["findings"], [])

    def test_detects_secrets_and_redacts_raw_values(self) -> None:
        aws_key = "AKIA" + "0123456789ABCDEF"
        gh_token = "ghp_" + "a1b2c3d4e5f6g7h8i9j0k1l2m3n4"
        stripe_key = "sk_live_" + "99887766554433221100aabb"
        slack_token = "xoxb-" + "1234567890-abcdef123456"
        generic_pw = "Tr0ub4dor&3_LiveSecret99!"
        priv_header = "-----BEGIN " + "RSA PRIVATE KEY-----"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "secrets.py").write_text(
                f'AWS_ACCESS_KEY_ID = "{aws_key}"\n'
                f'GITHUB_TOKEN = "{gh_token}"\n'
                f'STRIPE_KEY = "{stripe_key}"\n'
                f'SLACK_BOT_TOKEN = "{slack_token}"\n'
                f'db_password = "{generic_pw}"\n'
                f'KEY_PEM = "{priv_header}"\n',
                encoding="utf-8",
            )

            for fmt in ("text", "json"):
                proc = run_cli("--target", str(root), "--skip-external", "--format", fmt)
                self.assertEqual(proc.returncode, 1, msg=proc.stderr)
                # Raw secrets must NEVER appear in stdout or stderr
                combined = proc.stdout + proc.stderr
                self.assertNotIn(aws_key, combined)
                self.assertNotIn(gh_token, combined)
                self.assertNotIn(stripe_key, combined)
                self.assertNotIn(slack_token, combined)
                self.assertNotIn(generic_pw, combined)
                self.assertNotIn(priv_header, combined)

            payload = json.loads(
                run_cli("--target", str(root), "--skip-external", "--format", "json").stdout
            )
            rules = {item["rule_id"] for item in payload["findings"]}
            self.assertIn("secret-aws-access-key", rules)
            self.assertIn("secret-github-token", rules)
            self.assertIn("secret-stripe-live-key", rules)
            self.assertIn("secret-slack-token", rules)
            self.assertIn("secret-hardcoded-credential", rules)
            self.assertIn("secret-private-key", rules)

    def test_detects_risky_patterns_without_safe_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "risky.py").write_text(
                "import pickle\n"
                "import subprocess\n"
                "import yaml\n"
                "import requests\n"
                "requests.get('https://example.internal', verify=False)\n"
                "yaml.load(raw_text)\n"
                "subprocess.run('ls -la', shell=True)\n"
                "pickle.loads(raw_bytes)\n",
                encoding="utf-8",
            )
            (root / "tls.js").write_text(
                "const agent = new https.Agent({ rejectUnauthorized: false });\n",
                encoding="utf-8",
            )
            (root / "safe.py").write_text(
                "import os\n"
                "import yaml\n"
                "password = 'changeme'\n"
                "api_key = 'your_api_key_here'\n"
                "tpl = f'db_password = \"{user_password}\"'\n"
                "token = os.environ['API_KEY']\n"
                "a = yaml.safe_load(raw_text)\n"
                "b = yaml.load(raw_text, Loader=yaml.SafeLoader)\n",
                encoding="utf-8",
            )

            proc = run_cli("--target", str(root), "--skip-external", "--format", "json")
            self.assertEqual(proc.returncode, 1, msg=proc.stderr)
            payload = json.loads(proc.stdout)
            rules = {item["rule_id"] for item in payload["findings"]}
            files = {item["file"] for item in payload["findings"]}

            self.assertIn("config-tls-verify-disabled", rules)
            self.assertIn("code-unsafe-yaml-load", rules)
            self.assertIn("code-subprocess-shell-true", rules)
            self.assertIn("code-unsafe-pickle", rules)
            self.assertIn("risky.py", files)
            self.assertIn("tls.js", files)
            self.assertNotIn("safe.py", files)

    def test_skips_ignored_dirs_binary_and_oversized_files(self) -> None:
        aws_key = "AKIA" + "9876543210FEDCBA"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Ignored directories containing secrets should never be scanned
            (root / "node_modules" / "pkg").mkdir(parents=True)
            (root / "node_modules" / "pkg" / "index.js").write_text(
                f'const k = "{aws_key}";\n', encoding="utf-8"
            )
            (root / ".git").mkdir()
            (root / ".git" / "config").write_text(f"token = {aws_key}\n", encoding="utf-8")

            # Binary file (NUL byte)
            (root / "blob.bin").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00" + aws_key.encode())

            # Oversized file (> 1 KB)
            (root / "large.txt").write_text(("a" * 2048) + f"\n{aws_key}\n", encoding="utf-8")

            # Clean small file
            (root / "clean.py").write_text("x = 1\n", encoding="utf-8")

            proc = run_cli(
                "--target",
                str(root),
                "--skip-external",
                "--max-file-kb",
                "1",
                "--format",
                "json",
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            summary = payload["summary"]
            self.assertEqual(summary["files_scanned"], 1)
            self.assertEqual(summary["files_skipped_binary"], 1)
            self.assertEqual(summary["files_skipped_size"], 1)
            self.assertEqual(summary["total_findings"], 0)

    def _scan(self, files: dict[str, str], *args: str) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            proc = run_cli("--target", tmp, "--skip-external", "--format", "json", *args)
            self.assertIn(proc.returncode, (0, 1), msg=proc.stderr)
            return json.loads(proc.stdout)

    def test_names_source_files_over_the_size_limit(self) -> None:
        files = {"src/app.ts": "// x\n" * 500, "notes.txt": "x" * 2048}
        summary = self._scan(files, "--max-file-kb", "1")["summary"]
        self.assertEqual(summary["files_skipped_size"], 2)
        self.assertEqual(summary["source_files_skipped_size"], ["src/app.ts"])

    def test_flags_write_access_for_a_whole_workflow_only(self) -> None:
        jobs = "jobs:\n  build:\n    permissions:\n      contents: write\n    runs-on: ubuntu-latest\n"
        payload = self._scan({
            ".github/workflows/wide.yml": "on: push\n\npermissions:\n  pages: write\n  contents: write\n\n" + jobs,
            ".github/workflows/all.yml": "on: push\npermissions: write-all\n" + jobs,
            ".github/workflows/safe.yml": "on: push\npermissions:\n  contents: read\n\n" + jobs,
            "docs/wide.yml": "permissions:\n  contents: write\n",
        })
        found = [(f["file"], f["line"]) for f in payload["findings"] if f["rule_id"] == "ci-workflow-wide-write"]
        self.assertEqual(found, [(".github/workflows/all.yml", 2), (".github/workflows/wide.yml", 3)])

    def test_flags_npx_tools_without_a_fixed_version(self) -> None:
        def server(package: str) -> str:
            return json.dumps({"mcpServers": {"a": {"command": "npx", "args": ["-y", package, "serve"]}}}, indent=2)

        payload = self._scan({
            "none.json": server("@scope/tool"),
            "latest.json": server("tool@latest"),
            "pinned.json": server("@scope/tool@1.2.3"),
            "run.sh": "npx -y tool run\nnpx --yes @scope/tool@2.0.1 run\n# npx -y comment\n",
        })
        found = [(f["file"], f["evidence"]) for f in payload["findings"] if f["rule_id"] == "supply-chain-unpinned-npx"]
        self.assertEqual(found, [("latest.json", "tool"), ("none.json", "@scope/tool"), ("run.sh", "tool")])

    def test_enforces_max_findings_truncation_transparency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lines = [f"requests.get('https://x/{i}', verify=False)" for i in range(5)]
            (root / "many.py").write_text("\n".join(lines) + "\n", encoding="utf-8")

            json_proc = run_cli(
                "--target",
                str(root),
                "--skip-external",
                "--max-findings",
                "2",
                "--format",
                "json",
            )
            self.assertEqual(json_proc.returncode, 1)
            payload = json.loads(json_proc.stdout)
            summary = payload["summary"]
            self.assertTrue(summary["truncated"])
            self.assertEqual(summary["total_findings"], 5)
            self.assertEqual(summary["returned_findings"], 2)
            self.assertEqual(summary["omitted_findings"], 3)
            self.assertEqual(len(payload["findings"]), 2)

            text_proc = run_cli(
                "--target",
                str(root),
                "--skip-external",
                "--max-findings",
                "2",
                "--format",
                "text",
            )
            self.assertEqual(text_proc.returncode, 1)
            self.assertIn("TRUNCATED: showing 2 of 5 findings (3 omitted)", text_proc.stdout)

    def test_invalid_arguments_and_missing_target_return_exit_code_2(self) -> None:
        missing = run_cli("--target", "/nonexistent/path/for/security-review-test")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("does not exist", missing.stderr)

        bad_max = run_cli("--target", str(REPO_ROOT), "--max-findings", "0")
        self.assertEqual(bad_max.returncode, 2)

        bad_kb = run_cli("--target", str(REPO_ROOT), "--max-file-kb", "0")
        self.assertEqual(bad_kb.returncode, 2)

        bad_timeout = run_cli("--target", str(REPO_ROOT), "--timeout", "0")
        self.assertEqual(bad_timeout.returncode, 2)

    def test_skip_external_marks_all_external_scanners_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package-lock.json").write_text("{}", encoding="utf-8")
            (root / "requirements.txt").write_text("requests==2.31.0\n", encoding="utf-8")

            proc = run_cli("--target", str(root), "--skip-external", "--format", "json")
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            payload = json.loads(proc.stdout)
            scanners = {entry["name"]: entry for entry in payload["scanners"]}
            self.assertEqual(scanners["builtin-static"]["status"], "ran")
            for name in ("gitleaks", "osv-scanner", "npm-audit", "pip-audit", "semgrep"):
                self.assertIn(name, scanners)
                self.assertEqual(scanners[name]["status"], "skipped")
                self.assertIn("--skip-external", scanners[name]["reason"])

    def test_detects_cloud_ai_db_and_public_frontend_leaks_with_redaction(self) -> None:
        google_key = "AIza" + "SyA1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q"
        openai_key = "sk-proj-" + "AbCdEfGhIjKlMnOpQrStUvWxYz012345"
        anthropic_key = "sk-ant-api03-" + "ZyXwVuTsRqPoNmLkJiHgFeDcBa987654"
        azure_key = "YWJjZGVmZ2hpamtsbW5vcHFyc3R1dnd4eXoxMjM0NTY="
        db_pass = "SuperSecretDbPass99!"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "cloud.py").write_text(
                f'GOOGLE_KEY = "{google_key}"\n'
                f'OPENAI_KEY = "{openai_key}"\n'
                f'ANTHROPIC_KEY = "{anthropic_key}"\n'
                f'AZURE_CONN = "DefaultEndpointsProtocol=https;AccountName=demo;AccountKey={azure_key}"\n'
                f'DATABASE_URL = "postgresql://admin:{db_pass}@db.internal:5432/app"\n',
                encoding="utf-8",
            )
            (root / "client.ts").write_text(
                "const key = process.env.NEXT_PUBLIC_OPENAI_API_KEY;\n"
                "const ok = process.env.NEXT_PUBLIC_APP_URL;\n",
                encoding="utf-8",
            )
            (root / "safe_db.py").write_text(
                'LOCAL_URL = "postgresql://dev:changeme@localhost:5432/dev"\n',
                encoding="utf-8",
            )

            proc = run_cli("--target", str(root), "--skip-external", "--format", "json")
            self.assertEqual(proc.returncode, 1, msg=proc.stderr)
            combined = proc.stdout + proc.stderr
            for raw_secret in (google_key, openai_key, anthropic_key, azure_key, db_pass):
                self.assertNotIn(raw_secret, combined)

            payload = json.loads(proc.stdout)
            rules = {item["rule_id"] for item in payload["findings"]}
            files = {item["file"] for item in payload["findings"]}
            self.assertIn("secret-google-api-key", rules)
            self.assertIn("secret-openai-api-key", rules)
            self.assertIn("secret-anthropic-api-key", rules)
            self.assertIn("secret-azure-connection-key", rules)
            self.assertIn("secret-db-connection-url", rules)
            self.assertIn("secret-public-frontend-env", rules)
            self.assertIn("client.ts", files)
            self.assertNotIn("safe_db.py", files)

    def test_flags_sensitive_files_but_allows_env_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("PORT=3000\n", encoding="utf-8")
            (root / "cert.p12").write_bytes(b"\x00\x01binarykeystore")
            (root / ".env.example").write_text("API_KEY=your_api_key_here\n", encoding="utf-8")
            (root / ".env.template").write_text("SECRET_KEY=changeme\n", encoding="utf-8")

            proc = run_cli("--target", str(root), "--skip-external", "--format", "json")
            self.assertEqual(proc.returncode, 1, msg=proc.stderr)
            payload = json.loads(proc.stdout)
            flagged_files = {
                item["file"] for item in payload["findings"] if item["rule_id"] == "secret-sensitive-file"
            }
            self.assertEqual(flagged_files, {".env", "cert.p12"})


if __name__ == "__main__":
    unittest.main()
