#!/usr/bin/env python3
"""Advisory hook: warn an AI tool about fixed UI values, raw elements, and large files.

It runs after a file edit, reads the tool payload from stdin, and never blocks:
any error ends with exit code 0 and harmless output.

    python ui_check.py --runtime claude|codex|copilot|antigravity [--event pre-invocation]
"""

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

PATH_KEYS = ("file_path", "filePath", "path", "TargetFile")
WHOLE_KEYS = ("content", "file_text", "CodeContent")
NEW_KEYS = ("new_string", "newString", "new_str", "ReplacementContent")
OLD_KEYS = ("old_string", "oldString", "old_str", "TargetContent")
CHUNK_KEYS = ("edits", "replacements", "ReplacementChunks")
PATCH_START = "*** Begin Patch"

UI_EXT = {".css", ".scss", ".less", ".tsx", ".jsx", ".vue", ".svelte", ".html"}
STYLE_EXT = {".css", ".scss", ".less"}
COMPONENT_EXT = {".tsx", ".jsx", ".vue", ".svelte"}
CODE_EXT = UI_EXT | set(
    ".py .js .mjs .cjs .ts .java .kt .kts .go .rs .rb .php .c .h .cc .cpp .hpp .cs .swift .m .mm .scala "
    ".dart .sh .ps1 .sql .lua .r .ex .exs .clj .astro".split()
)
PRUNE = {"node_modules", ".git", "dist", "build", ".next", "vendor", "coverage", "venv", ".venv", "env", "__pycache__"}
TEST_DIRS = {"test", "tests", "__tests__", "__mocks__", "stories", "e2e"}

FILE_CAP = 5000
READ_CAP = 2_000_000
LINE_CAP = 2000
SIZE_LIMIT = 800
SHOWN = 5
STATE_AGE = 7 * 24 * 3600
STATE_ENV = "ULTIMATE_HARNESS_UI_CHECK_STATE"

HEADER = "UI and code check (advice, not a block):"
GUIDE_REUSE = (
    "Decide which case fits, then act: (1) reuse an existing token or component if its purpose matches; "
    "(2) create a new one if this value or pattern has its own meaning or will repeat; "
    "(3) keep it as a one-off if neither fits, and tell the user why. Do not force a reuse that does not fit."
)
GUIDE_ASKED = (
    "If the user asked for this fixed value, do not accept it silently. "
    "Tell the user the concern and offer a token or component alternative."
)
GUIDE_SIZE = "Put new features in a new module."


# --- input -------------------------------------------------------------------


def first(data: dict, keys: tuple):
    for key in keys:
        if isinstance(data.get(key), str):
            return data[key]
    return None


def decode(value):
    """Return parsed JSON when a value is a JSON string, else the value itself."""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError:
            pass
    return value


def new_lines(new: str, old) -> str:
    """Drop the lines that already stood in the replaced text."""
    if not old:
        return new
    seen = {line.strip() for line in old.splitlines()}
    return "\n".join(line for line in new.splitlines() if line.strip() not in seen)


def parse_patch(patch: str) -> list:
    files = {}
    current = None
    for line in patch.splitlines():
        match = re.match(r"\*\*\* (Add File|Update File|Move to|Delete File): (.+)", line)
        if match:
            kind, path = match.group(1), match.group(2).strip()
            if kind == "Delete File":
                current = None
            elif kind == "Move to" and current is not None:
                files[path] = files.pop(current, [])
                current = path
            else:
                current = path
                files.setdefault(current, [])
        elif line.startswith("+") and current is not None:
            files[current].append(line[1:])
    return [(path, "\n".join(lines)) for path, lines in files.items()]


def extract_args(args: dict, path=None) -> list:
    path = first(args, PATH_KEYS) or path
    found = []
    whole = first(args, WHOLE_KEYS)
    new = first(args, NEW_KEYS)
    if path and whole is not None:
        found.append((path, whole))
    if path and new is not None:
        found.append((path, new_lines(new, first(args, OLD_KEYS))))
    for key in CHUNK_KEYS:
        chunks = decode(args.get(key))
        if isinstance(chunks, list):
            for chunk in chunks:
                if isinstance(chunk, dict):
                    found += extract_args(chunk, path)
    return found


def extract(payload: dict) -> list:
    """Return [(path, added_text)] from any supported payload shape."""
    call = payload.get("toolCall")
    if isinstance(call, dict):
        args = call.get("args")
    else:
        args = payload.get("tool_input", payload.get("toolArgs"))
    args = decode(args)

    values = list(args.values()) if isinstance(args, dict) else [args]
    for value in values:
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, str) and PATCH_START in item:
                return parse_patch(item[item.index(PATCH_START) :])

    merged = {}
    for path, text in extract_args(args) if isinstance(args, dict) else []:
        merged.setdefault(path, []).append(text)
    return [(path, "\n".join(texts)) for path, texts in merged.items()]


# --- project -----------------------------------------------------------------


def find_root(path: Path):
    for marker in (".git", "package.json"):
        for folder in path.parents:
            if (folder / marker).exists():
                return folder
    return None


def read_text(path: Path) -> str:
    try:
        with open(path, "rb") as handle:
            return handle.read(READ_CAP).decode("utf-8", "replace")
    except OSError:
        return ""


def is_token_file(name: str) -> bool:
    lower = name.lower()
    return lower.startswith(("tokens.", "theme.", "tailwind.config.")) or (
        "tokens" in lower and Path(lower).suffix in STYLE_EXT | {".js", ".ts", ".mjs", ".cjs", ".json"}
    )


def is_test(rel: Path) -> bool:
    name = rel.name.lower()
    return any(part.lower() in TEST_DIRS for part in rel.parts[:-1]) or any(
        mark in name for mark in (".test.", ".spec.", ".stories.", ".story.")
    )


def is_shared_dir(parts: tuple) -> bool:
    parts = tuple(part.lower() for part in parts)
    pairs = set(zip(parts, parts[1:]))
    wanted = {("components", x) for x in ("ui", "common", "shared")} | {("shared", "components"), ("shared", "ui")}
    return "design-system" in parts or bool(pairs & wanted)


ELEMENT_NAMES = {
    "button": "button",
    "input": "input",
    "select": "select",
    "textarea": "textarea",
    "dialog": "dialog",
    "modal": "dialog",
}


def scan_project(root: Path):
    """Return (has_tokens, {element: shared component path}) from one bounded walk."""
    tokens = False
    components = {}
    count = 0
    isjunction = getattr(os.path, "isjunction", lambda _: False)
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in PRUNE and not isjunction(os.path.join(folder, d)))
        for name in sorted(files):
            count += 1
            if count > FILE_CAP:
                return tokens, components
            path = Path(folder, name)
            if path.is_symlink():
                continue
            rel = path.relative_to(root)
            suffix = path.suffix.lower()
            if not tokens:
                if is_token_file(name):
                    tokens = True
                elif suffix in STYLE_EXT:
                    text = read_text(path)
                    tokens = bool(re.search(r"@theme\b[^{;]*\{", text)) or (
                        len(re.findall(r"(?:^|[{;])\s*--[\w-]+\s*:", text, re.M)) >= 5
                    )
            if suffix in COMPONENT_EXT | {".ts", ".js"} and is_shared_dir(rel.parts[:-1]) and not is_test(rel):
                stem = path.stem if path.stem.lower() != "index" else path.parent.name
                element = ELEMENT_NAMES.get(stem.lower())
                if element:
                    components.setdefault(element, rel.as_posix())
    return tokens, components


# --- checks ------------------------------------------------------------------

COLOR_FN = r"\b(?:rgba?|hsla?|oklch)\(\s*-?\.?\d[^)]*\)"
HEX = r"(?<![\w&#/-])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])"
LENGTH = r"(?<![\w.#-])-?(\d*\.?\d+)(px|rem)\b"
SIZE_PROP = re.compile(
    r"(?<![\w$@-])"
    r"(?:(?:margin|padding)(?:-[a-z]+(?:-[a-z]+)?|(?:[A-Z][a-z]+)+)?|(?:row-|column-)?gap|rowGap|columnGap"
    r"|border-(?:[a-z]+-){0,2}radius|border(?:[A-Z][a-z]+){0,2}Radius|font-size|fontSize)"
    r"""["']?\s*:\s*(?:"([^"]*)"|'([^']*)'|`([^`]*)`|([^;{}\n,"'`]*))"""
)
FONT_PROP = re.compile(r"""(?<![\w-])(?:font-family\s*:\s*([^;{}]+)|fontFamily\s*:\s*(["'`][^\n]*))""")
TAILWIND = re.compile(r"(?<![\w-])-?[a-z][a-zA-Z0-9-]*-\[([^\]\s]*)\]")
NOT_VALUES = (
    r"url\([^)]*\)",
    r"""\b(?:href|xlink:href|id|to|for|htmlFor|src|action|data-[\w-]+|aria-[\w-]+)\s*=\s*\{?\s*(["'`])[^"'`]*\1""",
    r"""(?:querySelector(?:All)?|closest|matches|\$)\(\s*(["'`])[^"'`]*\1""",
    r"&#x?[0-9a-fA-F]+;",
    r"""(["'])--[\w-]+\1\s*:\s*(?:"[^"]*"|'[^']*'|[^,}]*)""",
    r"(?<![\w-])--[\w-]+\s*:[^;}]*",
    r"^\s*[$@][\w-]+\s*:[^;{]*;?\s*$",
)


def strip_noise(text: str, suffix: str) -> list:
    """Return the lines of text without comments, var() calls, and non-value uses of '#'."""
    blank = lambda match: "\n" * match.group(0).count("\n")
    text = re.sub(r"/\*.*?(?:\*/|\Z)|<!--.*?(?:-->|\Z)", blank, text, flags=re.S)
    lines = []
    for line in text.split("\n"):
        if suffix != ".css":
            line = re.sub(r"(^|[\s;{}(,])//.*$", r"\1", line)
        if len(line) > LINE_CAP or line.lstrip().startswith("@media") or re.match(r"\s*\*(?:\s|/|$)(?!.*\{)", line):
            line = ""
        while True:
            line, changed = re.subn(r"\bvar\((?:[^()]|\([^()]*\))*\)", "VAR", line)
            if not changed:
                break
        for pattern in NOT_VALUES:
            line = re.sub(pattern, "", line)
        lines.append(line)
    return lines


def bad_lengths(value: str) -> list:
    return [
        match.group(0)
        for match in re.finditer(LENGTH, value)
        if float(match.group(1)) != 0 and not (match.group(2) == "px" and float(match.group(1)) == 1)
    ]


def is_color_use(line: str, start: int, end: int, suffix: str) -> bool:
    """Tell a hex color from a CSS id selector or a '#123' in text."""
    if "{" in re.split(r"[;}\"']", line[end:])[0]:
        return False
    before = line[:start]
    if suffix in STYLE_EXT:
        return ":" in re.split(r"[{;]", before)[-1] or line.rstrip().endswith(";")
    return bool(re.search(r"""(?:[:=(\[,"'`]|\b(?:solid|dashed|dotted|double)|\d(?:px|rem|em|%))\s*$""", before)) or (
        line.rstrip().endswith(";") and ":" in before
    )


def value_findings(line: str, suffix: str) -> list:
    """Return [(value, message)] for the fixed values on one cleaned line."""
    found = []

    def tailwind(match):
        inner = match.group(1)
        if re.search(HEX + "|" + COLOR_FN, inner) or bad_lengths(inner.replace("_", " ")):
            found.append((match.group(0), f"uses the fixed Tailwind value {match.group(0)}."))
        return " "

    line = TAILWIND.sub(tailwind, line)
    for match in re.finditer(COLOR_FN, line):
        found.append((match.group(0), f"uses the fixed color {match.group(0)}."))
    line = re.sub(COLOR_FN, "COLOR", line)
    for match in re.finditer(HEX, line):
        if is_color_use(line, match.start(), match.end(), suffix):
            found.append((match.group(0), f"uses the fixed color {match.group(0)}."))
    for match in FONT_PROP.finditer(line):
        value = (match.group(1) or match.group(2)).strip()
        if match.group(2):
            quoted = re.match(r"""(["'`])(.*?)\1""", value)
            value = quoted.group(2) if quoted else ""
        value = re.split(r"""["'`]\s*[/>]""", value)[0].strip().rstrip("\"' ,")
        if value and not re.search(r"VAR|\$|theme\(|\binherit\b|\binitial\b|\bunset\b|^@", value):
            found.append((value, f"uses the fixed font {value}."))
    for match in SIZE_PROP.finditer(line):
        value = next((group for group in match.groups() if group is not None), "")
        sizes = bad_lengths(value)
        # A bare number in a React inline style means pixels.
        if "style={{" in line and re.fullmatch(r"\s*\d*\.?\d+\s*\}*\s*", value):
            number = value.strip(" }")
            if float(number) > 1:
                sizes = [number]
        found += [(size, f"uses the fixed size {size}.") for size in sizes]
    return found


def line_number(disk: list, added: str):
    target = added.strip()
    if not target:
        return None
    for exact in (True, False):
        for number, line in enumerate(disk, 1):
            if line.strip() == target if exact else target in line:
                return number
    return None


def is_generated(path: Path, rel: Path, disk: list) -> bool:
    name = path.name.lower()
    return (
        any(part in PRUNE for part in rel.parts[:-1])
        or any(mark in name for mark in (".min.", ".generated.", ".gen.", ".g.", "-lock.", ".lock", "_pb2.", ".pb."))
        or any(re.search(r"@generated|DO NOT EDIT|auto-?generated", line, re.I) for line in disk[:5])
    )


def check_file(path: Path, added: str, root, scan, label: str) -> list:
    """Return [(key, category, message)] for one edited file. scan(root) is called only when needed."""
    suffix = path.suffix.lower()
    if suffix not in CODE_EXT or not path.is_file():
        return []
    rel = path.relative_to(root) if root else Path(path.name)
    disk = read_text(path).splitlines()
    if is_generated(path, rel, disk):
        return []

    found = []

    def add(value, category, message, source=None):
        number = line_number(disk, source) if source is not None else None
        where = f"{label}:{number}" if number else label
        found.append((f"{path}\n{value}", category, f"{where} {message}"))

    if root and suffix in UI_EXT and not is_test(rel):
        raw = added.split("\n")
        clean = strip_noise(added, suffix)
        if not is_token_file(path.name):
            candidates = [(i, value_findings(line, suffix)) for i, line in enumerate(clean)]
            if any(items for _, items in candidates) and scan(root)[0]:
                for index, items in candidates:
                    for value, message in items:
                        add(value, "value", message, raw[index])
        if suffix in COMPONENT_EXT and not is_shared_dir(rel.parts[:-1]):
            text = "\n".join(clean)
            for match in re.finditer(r"<(button|input|select|textarea|dialog)(?=[\s/>]|$)", text, re.M):
                element = match.group(1)
                tag = re.split(r"/>|<", text[match.end() : match.end() + 500])[0]
                if element == "input" and re.search(r"""\btype\s*=\s*\{?\s*["'`](?:hidden|checkbox|radio|file)\b""", tag):
                    continue
                shared = scan(root)[1].get(element)
                if shared:
                    index = text.count("\n", 0, match.start())
                    add(
                        f"<{element}>",
                        "value",
                        f"uses a raw <{element}> element, but the shared component {shared} exists.",
                        raw[index],
                    )

    if len(disk) > SIZE_LIMIT:
        add("size", "size", f"has {len(disk)} lines (limit {SIZE_LIMIT}).")
    return found


# --- state -------------------------------------------------------------------


def state_dir() -> Path:
    folder = Path(os.environ.get(STATE_ENV) or Path.home() / ".cache" / "ultimate-harness" / "ui-check")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    return folder


def state_path(key: str) -> Path:
    return state_dir() / (hashlib.sha256(key.encode("utf-8", "replace")).hexdigest()[:32] + ".json")


def load_state(key) -> dict:
    state = {"seen": [], "pending": []}
    if key:
        try:
            data = json.loads(state_path(key).read_text(encoding="utf-8"))
            state.update({k: v for k, v in data.items() if k in state and isinstance(v, list)})
        except (OSError, ValueError, AttributeError):
            pass
    return state


def save_state(key: str, state: dict) -> None:
    target = state_path(key)
    temp = target.with_name(f"{target.name}.{os.getpid()}.tmp")
    temp.write_text(json.dumps(state), encoding="utf-8")
    os.replace(temp, target)
    limit = time.time() - STATE_AGE
    for old in target.parent.iterdir():
        try:
            if old.suffix in (".json", ".tmp") and old.stat().st_mtime < limit:
                old.unlink()
        except OSError:
            pass


# --- main --------------------------------------------------------------------


def build_message(payload: dict, base: str, state: dict, dedupe: bool):
    """Return the warning text or None. Record shown findings in state when dedupe is on."""
    findings = {}
    cache = {}

    def scan(root):
        if root not in cache:
            cache[root] = scan_project(root)
        return cache[root]

    for name, added in extract(payload):
        path = Path(name).expanduser()
        if not path.is_absolute():
            path = Path(base) / path
        path = Path(os.path.abspath(path))
        root = find_root(path)
        try:
            label = path.relative_to(root or os.path.abspath(base)).as_posix()
        except ValueError:
            label = path.as_posix()
        for key, category, message in check_file(path, added, root, scan, label):
            findings.setdefault(key, (category, message))

    if dedupe:
        seen = set(state["seen"])
        findings = {key: item for key, item in findings.items() if key not in seen}
    if not findings:
        return None
    shown = list(findings.items())[:SHOWN]
    if dedupe:
        state["seen"] += [key for key, _ in shown]

    lines = [HEADER] + [f"- {message}" for _, (_, message) in shown]
    if len(findings) > SHOWN:
        lines.append(f"and {len(findings) - SHOWN} more")
    categories = {category for _, (category, _) in shown}
    if "value" in categories:
        lines += [GUIDE_REUSE, GUIDE_ASKED]
    if "size" in categories:
        lines.append(GUIDE_SIZE)
    return "\n".join(lines)


def run(runtime: str, event: str, payload: dict):
    """Return the object to print, or None to print nothing."""
    antigravity = runtime == "antigravity"
    workspaces = payload.get("workspacePaths")
    workspace = workspaces[0] if isinstance(workspaces, list) and workspaces else None
    base = (workspace if antigravity else payload.get("cwd")) or os.getcwd()
    session = (
        payload.get("conversationId") if antigravity else payload.get("session_id") or payload.get("sessionId")
    )
    session = str(session) if session else None
    key = f"{runtime}:{session or ('workspace:' + str(base))}"

    if antigravity and event == "pre-invocation":
        state = load_state(key)
        if not state["pending"]:
            return {}
        message = "\n\n".join(state["pending"])
        state["pending"] = []
        save_state(key, state)
        return {"injectSteps": [{"ephemeralMessage": message}]}

    state = load_state(key)
    message = build_message(payload, str(base), state, dedupe=bool(session))
    if antigravity:
        if message:
            state["pending"] = (state["pending"] + [message])[-SHOWN:]
            save_state(key, state)
        return {}
    if not message:
        return None
    if session:
        try:
            save_state(key, state)
        except OSError:
            pass
    output = {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}
    if runtime == "copilot":
        output["additionalContext"] = message
    return output


def main(argv: list) -> int:
    options = dict(zip(argv[::2], argv[1::2]))
    runtime = options.get("--runtime", "")
    output = {} if runtime == "antigravity" else None
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "replace"))
        output = run(runtime, options.get("--event", ""), payload)
    except Exception:  # advisory hook: a failure must never disturb the AI tool
        pass
    if output is not None:
        sys.stdout.write(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
