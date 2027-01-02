#!/usr/bin/env python3
"""
sync_clues.py - Clue Catalog Management & Story Spec Verification Tool
Governs ideation catalog inspection and story spec verification:
  - clue-ideas-inventory.md
  - story design specs (.agent-artifacts/requirements/stories/husband-<name>/level-XX.md)
"""

import sys
import os
import re
import argparse
import json
from pathlib import Path

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

# Resolve detective-wifey workspace root cleanly whether invoked from the repo, a symlink, or ultimate-harness.
SCRIPT_DIR = Path(__file__).resolve().parent
INVENTORY_RELATIVE = Path(".agent-artifacts") / "requirements" / "stories" / "clues" / "clue-ideas-inventory.md"


def resolve_inventory_file(explicit_root: str | None = None, file_hint: str | None = None) -> Path:
    if explicit_root:
        candidate = Path(explicit_root).resolve()
        if not candidate.is_dir():
            raise FileNotFoundError(f"Workspace root does not exist: {candidate}")
        return candidate / INVENTORY_RELATIVE

    search_starts: list[Path] = [Path.cwd().resolve()]
    if file_hint:
        hint_path = Path(file_hint).resolve()
        search_starts.append(hint_path if hint_path.is_dir() else hint_path.parent)
    search_starts.append(Path.cwd().resolve() / "detective-wifey")
    search_starts.append(SCRIPT_DIR.parents[3])

    for start in search_starts:
        for candidate in (start, *start.parents):
            inv = candidate / INVENTORY_RELATIVE
            if inv.is_file():
                return inv
    return Path.cwd().resolve() / INVENTORY_RELATIVE

APP_PREFIX_MAP = {
    # Generic app names (Canonical SSOT)
    "internet-messaging": "CLUE-ZOLA",
    "banking": "CLUE-BANK",
    "ecommerce": "CLUE-POSH",
    "ride-hailing": "CLUE-GRAP",
    "web-browser": "CLUE-BROW",
    "personal-notes": "CLUE-NOTE",
    "photos": "CLUE-PHOT",
    "comms": "CLUE-COMM",
    "email": "CLUE-MAIL",
    "professional-network": "CLUE-LINK",
    "team-collaboration": "CLUE-TEAM",
    # Legacy alias support
    "zola": "CLUE-ZOLA",
    "vietpay": "CLUE-BANK",
    "poshee": "CLUE-POSH",
    "grap": "CLUE-GRAP",
    "netsurf": "CLUE-BROW",
}

APP_SECTION_MAP = {
    # Generic app names (Canonical SSOT)
    "internet-messaging": "1.1. Zola (Zalo Parody - Private Messaging)",
    "banking": "1.2. Bank / E-Wallet Parody (VietQR / MoMo Style)",
    "ecommerce": "1.3. Poshee (Shopee Parody - E-Commerce)",
    "ride-hailing": "1.4. Grap / Be (Ride Hailing & Delivery Parody)",
    "web-browser": "1.5. Web Browser & Search History (\"GooGle Parody\")",
    "photos": "1.6. Photos & Gallery",
    "comms": "1.7. SMS, Contacts & Call Logs",
    "personal-notes": "1.8. Notes & Calendar (\"Ghi Chú\" & \"Lịch\")",
    "email": "1.9. GeeMail (Email App)",
    "professional-network": "1.10. InkedLin (Professional Network Parody)",
    "team-collaboration": "1.11. Tim (Team Collaboration Parody)",
    # Legacy alias support
    "zola": "1.1. Zola (Zalo Parody - Private Messaging)",
    "vietpay": "1.2. Bank / E-Wallet Parody (VietQR / MoMo Style)",
    "poshee": "1.3. Poshee (Shopee Parody - E-Commerce)",
    "grap": "1.4. Grap / Be (Ride Hailing & Delivery Parody)",
    "netsurf": "1.5. Web Browser & Search History (\"GooGle Parody\")",
}


def read_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_text(path: Path, content: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def extract_inventory_clues(content: str) -> dict:
    """Extract clue IDs and summary from clue-ideas-inventory.md"""
    clues = {}
    pattern = re.compile(
        r"\|\s*`(CLUE-[A-Z]+-\d+)`\s*\|\s*\*\*([^*]+)\*\*\s*:?\s*(.*?)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|"
    )
    for match in pattern.finditer(content):
        clue_id, title, desc, sub_type, truth, diff = match.groups()
        clues[clue_id] = {
            "id": clue_id,
            "title": title.strip(),
            "description": desc.strip(),
            "sub_type": sub_type.strip(),
            "truth": truth.strip(),
            "difficulty": diff.strip(),
            "source": "inventory",
        }
    return clues


def cmd_list(args):
    """List clues from catalog."""
    inv_file = resolve_inventory_file(args.root)
    inv_text = read_text(inv_file)
    clues = extract_inventory_clues(inv_text)
    
    if args.app:
        target_prefix = APP_PREFIX_MAP.get(args.app.lower(), args.app.upper())
        clues = {k: v for k, v in clues.items() if k.startswith(target_prefix)}

    if args.json:
        print(json.dumps(list(clues.values()), indent=2, ensure_ascii=False))
        return

    print(f"\n[Clue Catalog] Found {len(clues)} clue(s) in catalog:\n")
    print(f"{'Clue ID':<16} | {'Title / Description':<45} | {'Truth / Twist':<25} | {'Diff':<8}")
    print("-" * 100)
    for cid, data in sorted(clues.items()):
        title = (data["title"][:42] + "...") if len(data["title"]) > 42 else data["title"]
        truth = (data["truth"][:22] + "...") if len(data["truth"]) > 22 else data["truth"]
        print(f"{cid:<16} | {title:<45} | {truth:<25} | {data['difficulty']:<8}")


def cmd_validate(args):
    """Validate clue IDs or format in a story design spec file."""
    inv_file = resolve_inventory_file(args.root, args.file)
    inv_clues = extract_inventory_clues(read_text(inv_file)) if inv_file.exists() else {}

    test_ids = []
    if args.ids:
        test_ids = [i.strip() for i in args.ids.split(",") if i.strip()]
    elif args.file:
        spec_text = read_text(Path(args.file))
        found = re.findall(r"`(CLUE-[A-Z]+-\d+)`", spec_text)
        test_ids = sorted(list(set(found)))
        print(f"Extracted {len(test_ids)} clue ID(s) from {args.file}")

    if not test_ids:
        print("No clue IDs supplied or found to validate.")
        return

    invalid_ids = [cid for cid in test_ids if not re.match(r"^CLUE-[A-Z]+-\d+$", cid)]
    matched_inv = [cid for cid in test_ids if cid in inv_clues]

    print("\n[Validation Results]")
    print(f"Total checked: {len(test_ids)}")
    print(f"Valid format: {len(test_ids) - len(invalid_ids)}")
    if inv_clues:
        print(f"Matched in ideation catalog: {len(matched_inv)} of {len(test_ids)}")
    if invalid_ids:
        print(f"Invalid format IDs: {', '.join(invalid_ids)}")
        sys.exit(1)
    else:
        print("All clue IDs follow valid naming convention!")


def cmd_add(args):
    """Add a new clue to both inventory and matrix."""
    clue_id = args.id.strip().upper()
    app = args.app.strip().lower()

    if not re.match(r"^CLUE-[A-Z]+-\d{2}$", clue_id):
        raise ValueError(f"Clue ID must follow pattern 'CLUE-<APP>-XX', got: {clue_id}")

    inv_file = resolve_inventory_file(args.root)
    inv_text = read_text(inv_file)
    inv_clues = extract_inventory_clues(inv_text)
    if clue_id in inv_clues:
        print(f"[Warning] Clue {clue_id} already exists in inventory. Skipping append.")
        return

    section_title = APP_SECTION_MAP.get(app)
    if not section_title:
        target_marker = "---"
    else:
        target_marker = f"### {section_title}"

    inv_row = f"| `{clue_id}` | **{args.title}:** {args.desc} | {args.type} | {args.truth} | {args.difficulty} |"

    if target_marker in inv_text:
        sec_idx = inv_text.find(target_marker)
        table_end = inv_text.find("\n\n---", sec_idx)
        if table_end == -1:
            table_end = inv_text.find("\n## ", sec_idx + len(target_marker))
        if table_end == -1:
            table_end = len(inv_text)
        
        new_inv_text = inv_text[:table_end].rstrip() + "\n" + inv_row + "\n" + inv_text[table_end:]
    else:
        new_inv_text = inv_text.rstrip() + f"\n\n### {app.capitalize()}\n\n| Clue ID | Clue Description | Sub-Type | Intended Truth / Twist | Difficulty |\n|---|---|---|---|---|\n{inv_row}\n"

    write_text(inv_file, new_inv_text)
    print(f"[Success] Added {clue_id} to {inv_file.name}")


LEVEL_QUESTION_COUNT = {0: 2, 1: 3, 2: 3, 3: 3}


def parse_tables(content: str) -> list[tuple[list[str], list[dict]]]:
    """Return (header keys, rows) for every markdown table. A header key is the text before '('."""
    tables: list[tuple[list[str], list[dict]]] = []
    header: list[str] | None = None
    for line in content.splitlines() + [""]:
        line = line.strip()
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip("|"))]
        if header is None:
            header = [c.split("(")[0].strip(" `*") for c in cells]
            tables.append((header, []))
        elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
            tables[-1][1].append(dict(zip(header, cells)))
    return tables


def table_rows(tables, *keys: str) -> list[dict]:
    return [row for header, rows in tables if set(keys) <= set(header) for row in rows]


def cell(row: dict, key: str) -> str:
    value = row.get(key, "").strip().strip("`").strip()
    return "" if value == "-" else value


def check_evidence_contract(content: str, confrontation_text: str, level: int) -> list[str]:
    """Check the tables of sections 3.3, 3.4 and 5.2 against the knowledgeGraph contract."""
    errors: list[str] = []
    tables = parse_tables(content)
    nodes = {cell(r, "nodeId") for r in table_rows(tables, "nodeId", "type")}
    edges = table_rows(tables, "edgeId", "beatId", "sourceNodeId", "targetNodeId")
    evidence = table_rows(tables, "evidenceId", "beatId", "strength", "proofs")
    leads = table_rows(parse_tables(confrontation_text), "beatId", "unverifiedWifeLine", "wifeLine")
    beats = {cell(r, "beatId"): r for r in leads}

    for name, found in (("nodes", nodes), ("edges", edges), ("evidence", evidence), ("lead questions (3.4)", beats)):
        if not found:
            errors.append(f"missing {name} table")
    if errors:
        return errors

    if len(beats) != len(leads):
        errors.append("a beatId has more than one lead question")
    expected = LEVEL_QUESTION_COUNT.get(level, 3)
    if len(beats) != expected:
        errors.append(f"level {level} needs {expected} questions, found {len(beats)}")
    weak = table_rows(parse_tables(confrontation_text), "beatId", "weakChoiceId", "wifeLine")
    for beat in beats:
        count = sum(cell(r, "beatId") == beat for r in weak)
        if count != 2:
            errors.append(f"{beat}: needs 2 weak lines, found {count}")

    seen_edges: set[str] = set()
    seen_pairs: set[frozenset] = set()
    for row in edges:
        edge_id, beat = cell(row, "edgeId"), cell(row, "beatId")
        ends = [cell(row, "sourceNodeId"), cell(row, "targetNodeId")]
        if beat not in beats:
            errors.append(f"{edge_id}: unknown beatId '{beat}'")
        if edge_id in seen_edges or frozenset(ends) in seen_pairs:
            errors.append(f"{edge_id}: true link listed twice (one link, one question)")
        seen_edges.add(edge_id)
        seen_pairs.add(frozenset(ends))
        errors.extend(f"{edge_id}: undeclared node '{n}'" for n in ends if n not in nodes)

    by_id: dict[str, tuple[str, str]] = {}
    proof_owner: dict[frozenset, str] = {}
    for row in evidence:
        ev_id, beat, strength = cell(row, "evidenceId"), cell(row, "beatId"), cell(row, "strength")
        if ev_id in by_id:
            errors.append(f"{ev_id}: duplicate evidenceId")
        by_id[ev_id] = (beat, strength)
        if beat not in beats:
            errors.append(f"{ev_id}: beatId '{beat}' is not in section 3.4")
        if strength not in ("undeniable", "deniable"):
            errors.append(f"{ev_id}: strength must be undeniable or deniable")
        proofs = [frozenset(p.strip() for p in span.split("+")) for span in re.findall(r"`([^`]+)`", row.get("proofs", ""))]
        if not proofs:
            errors.append(f"{ev_id}: no proofs")
        for proof in proofs:
            errors.extend(f"{ev_id}: undeclared node '{n}'" for n in sorted(proof - nodes))
            if proof_owner.setdefault(proof, beat) != beat:
                errors.append(f"{ev_id}: same proof is used by two questions")

    combined_beats: set[str] = set()
    for row in table_rows(tables, "beatId", "evidenceId 1", "evidenceId 2"):
        beat, first, second = cell(row, "beatId"), cell(row, "evidenceId 1"), cell(row, "evidenceId 2")
        combined_beats.add(beat)
        if first == second or by_id.get(first) != (beat, "deniable") or by_id.get(second) != (beat, "deniable"):
            errors.append(f"combined {first} + {second}: needs two different deniable items of '{beat}'")

    for row in table_rows(tables, "beatId", "evidenceId", "husbandLine"):
        beat, ev_id = cell(row, "beatId"), cell(row, "evidenceId")
        if by_id.get(ev_id) != (beat, "deniable"):
            errors.append(f"deniedReplies {ev_id}: needs a deniable item of '{beat}'")

    for beat, row in beats.items():
        if (beat, "undeniable") not in by_id.values():
            errors.append(f"{beat}: no undeniable evidence")
        for key in ("unverifiedWifeLine", "unlinkedWifeLine", "wifeLine", "onTrue", "onFalse"):
            if not cell(row, key):
                errors.append(f"{beat}: empty {key}")
        if beat in combined_beats and not cell(row, "combinedWifeLine"):
            errors.append(f"{beat}: combined evidence needs combinedWifeLine")
    return errors


def cmd_verify_spec(args):
    """Verify completeness and rules of a story design spec and its companion files."""
    spec_path = Path(args.spec_file)
    if not spec_path.exists():
        print(f"Error: Spec file not found: {spec_path}")
        sys.exit(1)

    content = read_text(spec_path)
    print(f"\n[Auditing Story Spec: {spec_path.name}]")

    # 1. Frontmatter check (simplified: requires frontmatter with husband and level)
    has_frontmatter = content.startswith("---") and "\n---" in content[3:]
    has_husband = bool(re.search(r"(?:husband|husbandId):\s*([\w-]+)", content))
    level_match = re.search(r"(?:level|levelNumber):\s*(\d)", content)

    fm_valid = has_frontmatter and has_husband and bool(level_match)
    print(f" - Frontmatter contract: {'PASS (Simplified husband & level)' if fm_valid else 'FAIL (requires husband and level)'}")

    # 1b. Check folder naming convention (must be husband-<name>)
    parent_dir = spec_path.parent.name
    is_husband_dir = parent_dir.startswith("husband-")
    print(f" - Folder convention: {'PASS (husband-<name>)' if is_husband_dir else f'FAIL (folder \"{parent_dir}\" must follow \"husband-<name>\")'}")

    # 1c. Check companion files (husband-profile.md, level-XX-storyboard.md, level-XX-phone-data.md)
    stem = spec_path.stem  # e.g. level-01
    profile_path = spec_path.parent / "husband-profile.md"
    storyboard_path = spec_path.parent / f"{stem}-storyboard.md"
    phone_data_path = spec_path.parent / f"{stem}-phone-data.md"

    has_profile = profile_path.exists()
    print(f" - Husband Profile SSOT (husband-profile.md): {'PASS' if has_profile else 'WARN (missing husband-profile.md in husband folder)'}")

    storyboard_ok = False
    if storyboard_path.exists():
        sb_content = read_text(storyboard_path)
        mermaid_blocks = re.findall(r"```mermaid[\s\S]*?```", sb_content)
        required_containers = ["subgraph ALL_SUSPECTS", "subgraph ALIASES", "subgraph APPS", "subgraph CLUE_NODES"]
        has_all_containers = all(c in sb_content for c in required_containers)
        storyboard_ok = len(mermaid_blocks) >= 2 and has_all_containers
        print(
            f" - Storyboard & Diagrams ({storyboard_path.name}): "
            f"{'PASS (Found ' + str(len(mermaid_blocks)) + ' Mermaid diagrams with ALL_SUSPECTS > ALIASES > APPS > CLUE_NODES)' if storyboard_ok else 'FAIL (Requires >=2 Mermaid diagrams and 4 containers: ALL_SUSPECTS, ALIASES, APPS, CLUE_NODES)'}"
        )
    else:
        print(f" - Storyboard & Diagrams ({storyboard_path.name}): WARN (missing {storyboard_path.name})")

    pronoun_warnings = []
    if phone_data_path.exists():
        pd_content = read_text(phone_data_path)
        # Detect self-contradictory Vietnamese address vs self-pronoun in the same utterance
        contradiction_pattern = re.compile(
            r"(?:Anh|Chị)\s+[A-ZÀ-Ỹ][\wÀ-ỹ]*\s+ơi[^\n”\"]*\b(?:giúp\s+a|giúp\s+anh|cho\s+a|cho\s+anh)\b",
            re.IGNORECASE,
        )
        for m in contradiction_pattern.finditer(pd_content):
            pronoun_warnings.append(m.group(0))
        if pronoun_warnings:
            print(f" - Vietnamese Pronoun Check ({phone_data_path.name}): WARN (Self-contradictory address/pronoun: {pronoun_warnings[0]!r})")
        else:
            print(f" - Vietnamese Pronoun Check ({phone_data_path.name}): PASS")

    # 2. Check essential numbered sections (supports both Vietnamese and English)
    required_prefixes = ["## 1.", "## 2.", "## 3.", "## 4.", "## 5.", "## 6.", "## 7."]
    missing_sec = [p for p in required_prefixes if p not in content]
    if missing_sec:
        print(f" - Section structure: FAIL (Missing section prefixes: {', '.join(missing_sec)})")
    else:
        print(" - Section structure: PASS (All canonical sections 1-7 present)")

    # 2b. Check Anti-Obviousness & Spoilers Guard (Anti-Pattern Filter)
    obvious_spoilers = [
        ("vợ có kiểm tra máy", "Direct exposition in chat (unrealistic dialogue)"),
        ("tiêu vặt cho bé", "Direct spoiler in notification/memo (too obvious)"),
        ("mã pin là 1310", "Explicit PIN disclosure in notes"),
        ("mã pin là 2026", "Explicit PIN disclosure in notes"),
    ]
    detected_spoilers = []
    content_lower = content.lower()
    for phrase, reason in obvious_spoilers:
        if phrase in content_lower:
            detected_spoilers.append(f"'{phrase}' ({reason})")

    lvl = int(level_match.group(1)) if level_match else 1
    spoilers_failed = bool(detected_spoilers)
    if spoilers_failed:
        print(f" - Known Spoiler Phrase Scan: FAIL (Level {lvl}: {'; '.join(detected_spoilers)})")
    else:
        print(" - Known Spoiler Phrase Scan: PASS (manual narrative/subtlety review still required)")

    # 3. Retired rules: retries are unlimited, so a spec must not declare strikes
    has_strikes = bool(re.search(r"allowedStrikes|\bstrikes?\b|lượt nghi ngờ|hết lượt", content, re.I))
    if has_strikes:
        print(" - Retired strike rules: FAIL (remove allowedStrikes / strikes; retries are unlimited)")
    else:
        print(" - Retired strike rules: PASS")
    if not level_match:
        print(" - Level number: FAIL (missing 'level: <0|1|2|3>' in frontmatter)")

    # 3b. Check confrontation question set (section 3.4)
    confrontation_match = re.search(r"^###\s+3\.4\b[\s\S]*?(?=^##\s|\Z)", content, re.M)
    has_confrontation = bool(confrontation_match)
    confrontation_text = confrontation_match.group(0) if confrontation_match else ""
    confrontation_em_dash = bool(re.search(r"[\u2014\u2013]", confrontation_text))
    missing_unverified = "unverifiedWifeLine" not in confrontation_text
    contract_errors = check_evidence_contract(content, confrontation_text, lvl) if has_confrontation else []
    if has_confrontation and "wrongSuspect" not in confrontation_text:
        contract_errors.append("missing wrongSuspect card")

    if not has_confrontation:
        print(" - Confrontation Question Set (### 3.4): FAIL (missing section ### 3.4 confrontationScript)")
    elif confrontation_em_dash:
        print(" - Confrontation Question Set (### 3.4): FAIL (contains forbidden em-dash or en-dash)")
    elif missing_unverified:
        print(" - Confrontation Question Set (### 3.4): FAIL (requires non-spoiler 'unverifiedWifeLine' prompts)")
    else:
        print(" - Confrontation Question Set (### 3.4): PASS")

    if contract_errors:
        print(f" - Evidence contract (3.3, 3.4, 5.2): FAIL ({'; '.join(contract_errors)})")
    elif has_confrontation:
        print(" - Evidence contract (3.3, 3.4, 5.2): PASS (manual 9-rule review still required)")

    # 4. Check clue formatting and extraction
    combined_spec_text = content + ("\n" + read_text(storyboard_path) if storyboard_path.exists() else "")
    spec_clues = sorted(list(set(re.findall(r"`(CLUE-[A-Z]+-\d+)`", combined_spec_text))))
    invalid_clues = [c for c in spec_clues if not re.match(r"^CLUE-[A-Z]+-\d+$", c)]

    if invalid_clues:
        print(f" - Clue formatting: FAIL (Invalid clue IDs: {', '.join(invalid_clues)})")
    else:
        print(f" - Clue formatting: PASS ({len(spec_clues)} valid clue IDs detected: {', '.join(spec_clues)})")

    confrontation_failed = (
        not has_confrontation
        or confrontation_em_dash
        or missing_unverified
        or bool(contract_errors)
    )
    if (
        missing_sec
        or invalid_clues
        or spoilers_failed
        or not is_husband_dir
        or confrontation_failed
        or has_strikes
        or (storyboard_path.exists() and not storyboard_ok)
    ):
        sys.exit(1)
    else:
        print("\nStory spec passed all validation checks!")


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", help="Path to detective-wifey repository root (defaults to auto-discovery from CWD or target spec)")

    parser = argparse.ArgumentParser(description="Clue catalog sync & verification tool for story builder")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # list
    p_list = subparsers.add_parser("list", parents=[common], help="List clues from catalog")
    p_list.add_argument("--app", help="Filter by app (internet-messaging, banking, ecommerce, ride-hailing, web-browser, photos, comms, personal-notes, email, professional-network, team-collaboration)")
    p_list.add_argument("--json", action="store_true", help="Output in JSON format")

    # validate
    p_val = subparsers.add_parser("validate", parents=[common], help="Validate clue IDs against catalog")
    p_val.add_argument("--ids", help="Comma-separated clue IDs")
    p_val.add_argument("--file", help="Path to markdown story spec file to extract clue IDs from")

    # add
    p_add = subparsers.add_parser("add", parents=[common], help="Add a new clue to ideation inventory")
    p_add.add_argument("--id", required=True, help="Clue ID (e.g. CLUE-ZOLA-07)")
    p_add.add_argument("--app", required=True, help="App identifier (internet-messaging, banking, ecommerce, etc.)")
    p_add.add_argument("--title", required=True, help="Short clue title")
    p_add.add_argument("--desc", required=True, help="Clue narrative description")
    p_add.add_argument("--type", required=True, help="Clue sub-type (e.g. Text Mismatch, Locked Chat)")
    p_add.add_argument("--truth", required=True, help="Intended truth or twist (Cheating, Innocent, Sugar)")
    p_add.add_argument("--difficulty", default="Medium", help="Difficulty (Easy, Medium, Hard)")
    p_add.add_argument("--app-display", help="App display name (e.g. VietPay)")
    p_add.add_argument("--app-link", help="Relative link to app features.md")
    p_add.add_argument("--component", help="Target component in app (e.g. VietPayHistoryView)")
    p_add.add_argument("--level", default="Level 1, 2", help="Target levels (e.g. Level 2, 3)")
    p_add.add_argument("--ac", help="Forensic acceptance criteria")

    # verify-spec
    p_vspec = subparsers.add_parser("verify-spec", parents=[common], help="Verify a story design spec file")
    p_vspec.add_argument("spec_file", help="Path to story design spec markdown file")

    args = parser.parse_args()

    if args.command == "list":
        cmd_list(args)
    elif args.command == "validate":
        cmd_validate(args)
    elif args.command == "add":
        cmd_add(args)
    elif args.command == "verify-spec":
        cmd_verify_spec(args)


if __name__ == "__main__":
    main()
