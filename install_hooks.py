"""Register the advisory UI check hook (hooks/ui_check.py) in each runtime's hook settings.

Merge only: every other setting and hook stays. An entry is ours when its command names ui_check.py.
"""

import copy
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

HOOK_RUNTIMES = ("antigravity", "claude", "codex", "copilot")
ANTIGRAVITY_KEY = "ultimate-harness-ui-check"
OURS = re.compile(r"""(?:^|[/\\"'\s])ui_check\.py""")


def script_paths(root: Path, home: Path) -> tuple[Path, Path]:
    """Return (source, installed) paths of the hook script."""
    return root / "hooks" / "ui_check.py", home / ".agents" / "hooks" / "ui_check.py"


def settings_path(home: Path, runtime: str) -> Path:
    return {
        "antigravity": home / ".gemini" / "config" / "hooks.json",
        "claude": home / ".claude" / "settings.json",
        "codex": home / ".codex" / "hooks.json",
        "copilot": home / ".copilot" / "hooks" / "ultimate-harness-ui-check.json",
    }[runtime]


def hook_command(script: Path, *args: str) -> str:
    """Quote only the path, so the command works in cmd, PowerShell, and bash."""
    python = "python" if os.name == "nt" else "python3"
    return " ".join([python, f'"{script.as_posix()}"', *args])


def _expect(value, kind: type, name: str):
    if not isinstance(value, kind):
        raise ValueError(f"{name} is not a JSON {'object' if kind is dict else 'list'}")
    return value


def _is_ours(handler) -> bool:
    return isinstance(handler, dict) and any(
        isinstance(handler.get(key), str) and OURS.search(handler[key]) for key in ("command", "bash", "powershell")
    )


def _merge_handlers(parent: dict, event: str, handler: dict) -> None:
    """Put handler in the flat list parent[event]. Update our entry in place and drop duplicates."""
    entries = _expect(parent.setdefault(event, []), list, event)
    mine = [i for i, entry in enumerate(entries) if _is_ours(entry)]
    if not mine:
        entries.append(handler)
        return
    entries[mine[0]] = {**entries[mine[0]], **handler}
    for index in reversed(mine[1:]):
        del entries[index]


def _merge_groups(parent: dict, event: str, matcher: str, handler: dict) -> None:
    """Put handler in a {matcher, hooks} group of parent[event] without touching other hooks."""
    groups = _expect(parent.setdefault(event, []), list, event)
    placed = False
    for group in list(groups):
        hooks = _expect(_expect(group, dict, f"{event} entry").get("hooks", []), list, f"{event} hooks")
        mine = [h for h in hooks if _is_ours(h)]
        if not mine:
            continue
        others = [h for h in hooks if not _is_ours(h)]
        if not placed and (not others or group.get("matcher") == matcher):
            position = hooks.index(mine[0])
            merged = {**mine[0], **handler}
            hooks[:] = [h for h in hooks if not _is_ours(h)]
            hooks.insert(position, merged)
            group["matcher"] = matcher
            placed = True
        else:
            hooks[:] = others
            if not others:
                groups.remove(group)
    if not placed:
        groups.append({"matcher": matcher, "hooks": [handler]})


def merged_settings(data: dict, runtime: str, script: Path) -> dict:
    """Return a copy of data with our hook registered. Raise ValueError on an unexpected shape."""
    result = copy.deepcopy(_expect(data, dict, "the top level"))
    command = hook_command(script, "--runtime", runtime)
    handler = {"type": "command", "command": command, "timeout": 10}

    if runtime in ("claude", "codex"):
        matcher = "Edit|Write|MultiEdit" if runtime == "claude" else "apply_patch|Edit|Write"
        _merge_groups(_expect(result.setdefault("hooks", {}), dict, "hooks"), "PostToolUse", matcher, handler)
    elif runtime == "antigravity":
        section = _expect(result.setdefault(ANTIGRAVITY_KEY, {}), dict, ANTIGRAVITY_KEY)
        _merge_groups(section, "PostToolUse", "write_to_file|replace_file_content|multi_replace_file_content", handler)
        before = {**handler, "command": hook_command(script, "--runtime", runtime, "--event", "pre-invocation")}
        _merge_handlers(section, "PreInvocation", before)
    else:
        result.setdefault("version", 1)
        hooks = _expect(result.setdefault("hooks", {}), dict, "hooks")
        _merge_handlers(hooks, "postToolUse", {"type": "command", "bash": command, "powershell": command, "timeoutSec": 10})
    return result


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _write(path: Path, data: dict) -> None:
    """Write atomically. A symlinked settings file stays a symlink."""
    target = path.resolve() if path.is_symlink() else path
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        if target.exists():
            shutil.copymode(target, temp)
        os.replace(temp, target)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def register(home: Path, runtime: str, script: Path, *, dry_run: bool) -> None:
    path = settings_path(home, runtime)
    try:
        data = _load(path)
        merged = merged_settings(data, runtime, script)
        if merged == data:
            print(f"[ok] {path} (UI check hook registered)")
            return
        if dry_run:
            print(f"[dry-run:register] {path}")
            return
        _write(path, merged)
    except (OSError, ValueError) as exc:
        print(f"[skip] {path} (UI check hook not registered: {exc})")
        return
    print(f"[register] {path}")
    if runtime == "codex":
        print("Run /hooks in Codex once to trust the UI check hook.")


def registration_state(home: Path, runtime: str, script: Path) -> str:
    """Return ok, missing, outdated, or invalid (unreadable settings file)."""
    path = settings_path(home, runtime)
    try:
        data = _load(path)
        merged = merged_settings(data, runtime, script)
    except (OSError, ValueError):
        return "invalid"
    if merged == data:
        return "ok"
    return "outdated" if OURS.search(json.dumps(data)) else "missing"
