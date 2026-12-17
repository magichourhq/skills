#!/usr/bin/env python3
"""Offline validation and routing benchmark suite for magichourhq/skills."""

from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "into",
    "is", "it", "my", "no", "of", "on", "or", "our", "the", "this", "to", "use",
    "using", "when", "while", "with", "your",
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if len(w) > 1 and w not in STOPWORDS]


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: missing opening YAML frontmatter delimiter")
    end = text.find("\n---", 4)
    if end == -1:
        raise ValueError(f"{path}: missing closing YAML frontmatter delimiter")
    block = text[4:end]
    meta: dict[str, str] = {}
    current_key: str | None = None
    for raw_line in block.splitlines():
        if not raw_line.strip() or raw_line.strip().startswith("#"):
            continue
        if re.match(r"^[a-zA-Z0-9_-]+\s*:", raw_line):
            key, _, val = raw_line.partition(":")
            current_key = key.strip()
            meta[current_key] = val.strip().strip("\"\x27")
        elif current_key and raw_line.startswith(" "):
            meta[current_key] = (meta[current_key] + " " + raw_line.strip()).strip()
    return meta


def check_skills() -> tuple[dict[str, dict[str, str]], list[str]]:
    errors: list[str] = []
    skills: dict[str, dict[str, str]] = {}
    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"Missing SKILL.md in {skill_dir.relative_to(ROOT)}")
            continue
        try:
            meta = parse_frontmatter(skill_md)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        name = meta.get("name", "")
        desc = meta.get("description", "")
        if name != skill_dir.name:
            errors.append(f"{skill_md.relative_to(ROOT)}: frontmatter name {name!r} != folder {skill_dir.name!r}")
        if len(desc) < 25:
            errors.append(f"{skill_md.relative_to(ROOT)}: description too short ({len(desc)} chars)")
        # Combine SKILL.md and any references/*.md for term/security checks
        corpus_parts = [skill_md.read_text(encoding="utf-8")]
        refs_dir = skill_dir / "references"
        if refs_dir.is_dir():
            for ref in sorted(refs_dir.rglob("*.md")):
                corpus_parts.append(ref.read_text(encoding="utf-8"))
        full_text = "\n".join(corpus_parts)
        if re.search(r"mhk_live_[A-Za-z0-9]{16,}", full_text):
            errors.append(f"{skill_dir.relative_to(ROOT)}: potential live API key detected")
        skills[skill_dir.name] = {"name": name, "description": desc, "corpus": full_text}
    if not skills:
        errors.append("No skills found under skills/")
    return skills, errors


def check_manifests() -> list[str]:
    errors: list[str] = []
    manifests = [
        "gemini-extension.json",
        "mcp.json",
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
    ]
    for rel in manifests:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"Missing manifest: {rel}")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")
            continue
        # Validate referenced relative paths where present
        for key in ("skills", "logo"):
            val = data.get(key)
            if isinstance(val, str) and not val.startswith("http"):
                target = (ROOT / val.lstrip("./")).resolve()
                if not target.exists():
                    errors.append(f"{rel}: {key} path {val!r} does not exist")
        iface = data.get("interface")
        if isinstance(iface, dict):
            icon = iface.get("composerIcon")
            if isinstance(icon, str) and not (ROOT / icon.lstrip("./")).exists():
                errors.append(f"{rel}: composerIcon {icon!r} does not exist")
        mcp_servers = data.get("mcpServers")
        if isinstance(mcp_servers, dict):
            mh = mcp_servers.get("magic-hour", {})
            url = mh.get("url", "")
            if url != "https://mcp.magichour.ai/":
                errors.append(f"{rel}: unexpected MCP URL {url!r}")
    return errors


def strip_code_blocks(md: str) -> str:
    return re.sub(r"```[\s\S]*?```", "", md)


def check_relative_links() -> list[str]:
    errors: list[str] = []
    md_files = [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md")) + sorted(SKILLS_DIR.glob("*/SKILL.md"))
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for md_path in md_files:
        if not md_path.exists():
            continue
        content = strip_code_blocks(md_path.read_text(encoding="utf-8"))
        for match in link_re.finditer(content):
            href = match.group(1).strip().split()[0]
            if not href or href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_part = href.split("#", 1)[0]
            if not target_part:
                continue
            resolved = (md_path.parent / target_part).resolve()
            if not resolved.exists():
                errors.append(f"Broken relative link in {md_path.relative_to(ROOT)}: {href}")
    return errors


def rank_skills(prompt: str, skills: dict[str, dict[str, str]]) -> list[tuple[float, str]]:
    query_tokens = tokenize(prompt)
    docs = {
        name: tokenize(name.replace("-", " ") + " " + info["description"])
        for name, info in skills.items()
    }
    n_docs = len(docs)
    df: Counter[str] = Counter()
    for toks in docs.values():
        for t in set(toks):
            df[t] += 1
    avg_len = sum(len(toks) for toks in docs.values()) / max(n_docs, 1)
    k1, b = 1.5, 0.75
    scored: list[tuple[float, str]] = []
    for name, toks in docs.items():
        tf = Counter(toks)
        dl = len(toks)
        score = 0.0
        for qt in query_tokens:
            if qt not in tf:
                continue
            idf = math.log(1 + (n_docs - df[qt] + 0.5) / (df[qt] + 0.5))
            denom = tf[qt] + k1 * (1 - b + b * dl / max(avg_len, 1.0))
            score += idf * (tf[qt] * (k1 + 1)) / denom
        scored.append((score, name))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored


def check_cases(skills: dict[str, dict[str, str]]) -> tuple[int, list[str]]:
    cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
    errors: list[str] = []
    passed = 0
    for case in cases:
        cid = case["id"]
        expected = case["expected_skill"]
        if expected not in skills:
            errors.append(f"Case {cid}: expected skill {expected!r} does not exist")
            continue
        corpus = skills[expected]["corpus"]
        case_ok = True
        for term in case.get("required_terms", []):
            if term not in corpus:
                errors.append(f"Case {cid} ({expected}): required term {term!r} not found in SKILL.md/references")
                case_ok = False
        ranked = rank_skills(case["prompt"], skills)
        top3 = [name for _, name in ranked[:3]]
        if expected not in top3:
            errors.append(f"Case {cid}: expected {expected!r} in top 3 triggers, got {top3}")
            case_ok = False
        if case_ok:
            passed += 1
    return passed, errors


def main() -> int:
    skills, skill_errors = check_skills()
    manifest_errors = check_manifests()
    link_errors = check_relative_links()
    cases_passed, case_errors = check_cases(skills)

    all_errors = skill_errors + manifest_errors + link_errors + case_errors
    total_cases = len(json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8")))
    print(f"Skills validated:    {len(skills)} (errors: {len(skill_errors)})")
    print(f"Manifests checked:   6 (errors: {len(manifest_errors)})")
    print(f"Link check errors:   {len(link_errors)}")
    print(f"Routing eval cases:  {cases_passed}/{total_cases} passed (errors: {len(case_errors)})")
    if all_errors:
        print("\nFAILURES:")
        for err in all_errors:
            print(f"  - {err}")
        return 1
    print("\nALL OFFLINE EVALS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
