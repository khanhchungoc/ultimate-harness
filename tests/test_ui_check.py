"""Behavior tests for hooks/ui_check.py, run as a subprocess with stdin payloads."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "hooks" / "ui_check.py"
TOKENS = ":root { --a: #111111; --b: #222222; }\n"


class UiCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.project = self.tmp / "project"
        (self.project / ".git").mkdir(parents=True)
        self.env = {
            **os.environ,
            "HOME": str(self.tmp / "home"),
            "USERPROFILE": str(self.tmp / "home"),
            "ULTIMATE_HARNESS_UI_CHECK_STATE": str(self.tmp / "state"),
        }

    def write(self, name: str, text: str) -> Path:
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_hook(self, payload, runtime: str = "claude", *extra: str) -> str:
        data = payload if isinstance(payload, str) else json.dumps(payload)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--runtime", runtime, *extra],
            input=data.encode("utf-8"),
            capture_output=True,
            env=self.env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        return result.stdout.decode("utf-8")

    def claude(self, name: str, text: str, session: str | None = None) -> str:
        """Write a file, run the Claude Write payload, and return the warning or ''."""
        path = self.write(name, text)
        payload = {"cwd": str(self.project), "tool_input": {"file_path": str(path), "content": text}}
        if session:
            payload["session_id"] = session
        out = self.run_hook(payload)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""

    def tokens(self) -> None:
        self.write("src/tokens.css", TOKENS)

    def test_fixed_values_need_tokens(self) -> None:
        text = "const s = {\n  color: '#ff0000',\n  padding: '13px',\n  fontFamily: 'Inter, sans-serif',\n};\n"
        self.assertEqual(self.claude("src/Card.tsx", text), "")
        self.tokens()
        message = self.claude("src/Card.tsx", text)
        self.assertIn("UI and code check (advice, not a block):", message)
        self.assertIn("src/Card.tsx:2 uses the fixed color #ff0000.", message)
        self.assertIn("src/Card.tsx:3 uses the fixed size 13px.", message)
        self.assertIn("uses the fixed font Inter, sans-serif.", message)
        self.assertIn("Do not force a reuse that does not fit.", message)
        self.assertIn("do not accept it silently", message)
        self.assertNotIn("new module", message)

    def test_css_colors_and_tailwind_arbitrary_values(self) -> None:
        self.tokens()
        message = self.claude("a.css", ".a {\n  color: rgb(1, 2, 3);\n  margin: 2rem auto;\n}\n")
        self.assertIn("a.css:2 uses the fixed color rgb(1, 2, 3).", message)
        self.assertIn("a.css:3 uses the fixed size 2rem.", message)
        message = self.claude("B.jsx", '<div className="bg-[#123456] p-[13px] m-[1px] w-[var(--w)]" />\n')
        self.assertIn("Tailwind value bg-[#123456].", message)
        self.assertIn("Tailwind value p-[13px].", message)
        self.assertEqual(message.count("uses the"), 2)

    def test_allowed_and_false_positive_cases_are_silent(self) -> None:
        self.tokens()
        css = (
            ":root {\n  --brand: #ff0000;\n  --gap: 12px;\n}\n#fade {\n  color: var(--brand, #000);\n"
            "  margin: 0 1px;\n  fill: url(#abc);\n}\na:hover #add { gap: var(--gap); }\n"
            "/* color: #123123; */\n@media (min-width: 600px) {\n}\n"
        )
        self.assertEqual(self.claude("a.css", css), "")
        html = (
            '<a href="#abc" id="#fed">Issue #123 &#1234;</a>\n// #ff0000\n'
            "<script>document.querySelector('#add')</script>\n"
        )
        self.assertEqual(self.claude("a.html", html), "")
        for name in ("theme.ts", "design-tokens.css", "tailwind.config.js", "Card.test.tsx"):
            self.assertEqual(self.claude(name, "export default { color: '#ff0000' };\n"), "", name)

    def test_claude_edit_skips_lines_that_already_stood(self) -> None:
        self.tokens()
        path = self.write("a.css", "a {\n  color: #aaaaaa;\n  background: #bbbbbb;\n}\n")
        payload = {
            "cwd": str(self.project),
            "tool_input": {
                "file_path": "a.css",
                "edits": [{"old_string": "  color: #aaaaaa;", "new_string": "  color: #aaaaaa;\n  background: #bbbbbb;"}],
            },
        }
        out = self.run_hook(payload)
        self.assertIn("#bbbbbb", out)
        self.assertNotIn("#aaaaaa", out)
        self.assertTrue(path.is_file())

    def test_raw_elements_only_with_a_shared_component(self) -> None:
        text = '<button onClick={() => go()}>Go</button>\n<input type="checkbox" />\n<select />\n<Input />\n'
        self.assertEqual(self.claude("src/Page.tsx", text), "")
        self.write("src/components/ui/button.tsx", "export {};\n")
        self.write("src/components/ui/Input.tsx", "export {};\n")
        message = self.claude("src/Page.tsx", text)
        self.assertIn(
            "src/Page.tsx:1 uses a raw <button> element, but the shared component "
            "src/components/ui/button.tsx exists.",
            message,
        )
        self.assertNotIn("<input>", message)
        self.assertNotIn("<select>", message)
        self.assertEqual(self.claude("src/components/ui/Other.tsx", "<button />\n"), "")

    def test_file_size_limit(self) -> None:
        self.assertEqual(self.claude("ok.py", "x = 1\n" * 800), "")
        message = self.claude("big.py", "x = 1\n" * 801)
        self.assertIn("big.py has 801 lines (limit 800).", message)
        self.assertIn("Put new features in a new module.", message)
        self.assertNotIn("reuse", message)
        self.assertEqual(self.claude("app.min.js", "x\n" * 900), "")
        self.assertEqual(self.claude("package-lock.json", "x\n" * 900), "")

    def test_dedupe_per_session_and_cap(self) -> None:
        self.tokens()
        text = "".join(f".c{i} {{ color: #00000{i}; }}\n" for i in range(2, 9))
        message = self.claude("a.css", text, session="s1")
        self.assertIn("and 2 more", message)
        second = self.claude("a.css", text, session="s1")
        self.assertIn("#000007", second)
        self.assertNotIn("#000002", second)
        self.assertEqual(self.claude("a.css", text, session="s1"), "")
        self.assertIn("#000002", self.claude("a.css", text, session="s2"))
        self.assertIn("#000002", self.claude("a.css", text))
        self.assertIn("#000002", self.claude("a.css", text))

    def test_codex_patch(self) -> None:
        self.tokens()
        self.write("new.css", "a {\n  color: #abcdef;\n}\n")
        patch = (
            "*** Begin Patch\n*** Update File: old.css\n*** Move to: new.css\n@@\n-  color: #000000;\n"
            "+  color: #abcdef;\n*** Delete File: gone.css\n*** End Patch\n"
        )
        for command in (patch, ["apply_patch", patch]):
            payload = {"tool_name": "apply_patch", "cwd": str(self.project), "tool_input": {"command": command}}
            out = json.loads(self.run_hook(payload, "codex"))
            self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PostToolUse")
            self.assertIn("new.css:2 uses the fixed color #abcdef.", out["hookSpecificOutput"]["additionalContext"])
            self.assertNotIn("#000000", out["hookSpecificOutput"]["additionalContext"])

    def test_copilot_both_forms(self) -> None:
        self.tokens()
        self.write("a.css", "a { color: #abcdef; }\n")
        cwd = str(self.project)
        args = {"path": "a.css", "old_str": "x", "new_str": "a { color: #abcdef; }"}
        payloads = [
            {"toolName": "edit", "toolArgs": args, "cwd": cwd},
            {"toolName": "edit", "toolArgs": json.dumps(args), "cwd": cwd},
            {"tool_name": "create", "cwd": cwd, "tool_input": {"filePath": "a.css", "content": args["new_str"]}},
            {
                "tool_name": "multi",
                "cwd": cwd,
                "tool_input": {"replacements": [{"filePath": "a.css", "oldString": "", "newString": args["new_str"]}]},
            },
        ]
        for payload in payloads:
            out = json.loads(self.run_hook(payload, "copilot"))
            self.assertIn("#abcdef", out["additionalContext"])
            self.assertEqual(out["additionalContext"], out["hookSpecificOutput"]["additionalContext"])
        view = {"toolName": "view", "toolArgs": {"path": "a.css"}, "cwd": cwd}
        self.assertEqual(self.run_hook(view, "copilot"), "")

    def test_antigravity_queues_then_flushes_once(self) -> None:
        self.tokens()
        self.write("a.css", "a { color: #abcdef; }\n")
        base = {"conversationId": "c1", "workspacePaths": [str(self.project)]}
        chunks = json.dumps([{"TargetContent": "x", "ReplacementContent": "a { color: #abcdef; }"}])
        edit = {**base, "toolCall": {"args": {"TargetFile": "a.css", "ReplacementChunks": chunks}}}
        flush = ("--event", "pre-invocation")

        self.assertEqual(self.run_hook(base, "antigravity", *flush), "{}")
        self.assertEqual(self.run_hook(edit, "antigravity"), "{}")
        out = json.loads(self.run_hook(base, "antigravity", *flush))
        self.assertIn("#abcdef", out["injectSteps"][0]["ephemeralMessage"])
        self.assertEqual(self.run_hook(base, "antigravity", *flush), "{}")

        no_id = {"workspacePaths": [str(self.project)]}
        self.run_hook({**no_id, "toolCall": edit["toolCall"]}, "antigravity")
        self.assertIn("#abcdef", self.run_hook(no_id, "antigravity", *flush))

    def test_bad_input_is_harmless(self) -> None:
        for data in ("not json", "", "[1]", '{"tool_input": {"file_path": 5}}', '{"toolCall": {"args": "x"}}'):
            for runtime in ("claude", "codex", "copilot"):
                self.assertEqual(self.run_hook(data, runtime), "", data)
            self.assertEqual(self.run_hook(data, "antigravity"), "{}", data)
            self.assertEqual(self.run_hook(data, "antigravity", "--event", "pre-invocation"), "{}", data)


if __name__ == "__main__":
    unittest.main()
