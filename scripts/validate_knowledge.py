#!/usr/bin/env python3
"""
Validate knowledge files, agent definitions, and soul files.
Checks that all expected files are present in the correct locations.
"""

import os
import sys
from pathlib import Path

# Project root is one level up from scripts/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
AGENTS_DIR = PROJECT_ROOT / "agents"
EXPECTED_KNOWLEDGE_COUNT = 103

# Knowledge categories (from CyberRoninQuest/knowledge/production)
KNOWLEDGE_CATEGORIES = [
    "platforms",
    "regions",
    "graphics",
    "cameras",
    "post_production",
    "transmission",
    "specialized",
    "rates",
    "labor",
    "documentary",
    "broadcast",
    "wireless",
    "sustainability",
    "audio_post",
    "templates",
    "power",
    "live_workflows",
    "legal",
    "safety",
]

# Active agents (role-based architecture)
ACTIVE_AGENTS = ["shogun", "ryu", "kaito", "akira", "aiko", "hana"]

# soul.md is now shared at agents/soul.md, not per-agent
# Required files per agent (just definition.md)
AGENT_REQUIRED_FILES = ["definition.md"]


def validate_knowledge():
    """Validate knowledge files exist and are properly categorized."""
    print("=" * 60)
    print("KNOWLEDGE FILE VALIDATION")
    print("=" * 60)

    issues = []
    total_md_files = 0

    # Check each category folder exists
    for category in KNOWLEDGE_CATEGORIES:
        cat_path = KNOWLEDGE_DIR / category
        if not cat_path.exists():
            issues.append(f"  MISSING FOLDER: knowledge/{category}/")
            continue

        md_files = list(cat_path.glob("*.md"))
        count = len(md_files)
        total_md_files += count
        status = f"  {category}/: {count} files"
        print(status)
        if count == 0:
            issues.append(f"  EMPTY: knowledge/{category}/ (no .md files)")

    # Check for files in other category folders (not in the expected list)
    if KNOWLEDGE_DIR.exists():
        for item in KNOWLEDGE_DIR.iterdir():
            if item.is_dir() and item.name not in KNOWLEDGE_CATEGORIES and item.name != "__pycache__":
                md_files = list(item.glob("*.md"))
                count = len(md_files)
                total_md_files += count
                print(f"  {item.name}/ (EXTRA CATEGORY): {count} files")

    print(f"\n  TOTAL knowledge .md files: {total_md_files}")
    print(f"  EXPECTED: {EXPECTED_KNOWLEDGE_COUNT}")

    if total_md_files == EXPECTED_KNOWLEDGE_COUNT:
        print("  STATUS: PASS")
    elif total_md_files == 0:
        print("  STATUS: FAIL — No knowledge files found")
        issues.append(
            f"  CRITICAL: 0 of {EXPECTED_KNOWLEDGE_COUNT} knowledge files present"
        )
    else:
        print(f"  STATUS: PARTIAL — {total_md_files}/{EXPECTED_KNOWLEDGE_COUNT}")
        issues.append(
            f"  MISMATCH: Found {total_md_files}, expected {EXPECTED_KNOWLEDGE_COUNT}"
        )

    return issues, total_md_files


def validate_agents():
    """Validate agent definition files and shared soul.md."""
    print("\n" + "=" * 60)
    print("AGENT FILE VALIDATION")
    print("=" * 60)

    issues = []
    total_definitions = 0

    # Check shared soul.md
    print("\n  SHARED PHILOSOPHY:")
    soul_path = AGENTS_DIR / "soul.md"
    if soul_path.exists():
        size = soul_path.stat().st_size
        print(f"    soul.md: FOUND ({size} bytes)")
    else:
        issues.append("  MISSING: agents/soul.md (shared philosophy)")
        print("    soul.md: MISSING")

    # Check active agents
    print("\n  ACTIVE AGENTS:")
    for agent in ACTIVE_AGENTS:
        agent_path = AGENTS_DIR / agent
        if not agent_path.exists():
            issues.append(f"  MISSING FOLDER: agents/{agent}/")
            print(f"    {agent}/: MISSING")
            continue

        for req_file in AGENT_REQUIRED_FILES:
            file_path = agent_path / req_file
            if file_path.exists():
                size = file_path.stat().st_size
                if req_file == "definition.md":
                    total_definitions += 1
                print(f"    {agent}/{req_file}: FOUND ({size} bytes)")
            else:
                issues.append(f"  MISSING: agents/{agent}/{req_file}")
                print(f"    {agent}/{req_file}: MISSING")

    print(f"\n  TOTAL definition.md files: {total_definitions}/{len(ACTIVE_AGENTS)}")

    return issues, total_definitions


def validate_structure():
    """Validate critical project structure."""
    print("\n" + "=" * 60)
    print("PROJECT STRUCTURE VALIDATION")
    print("=" * 60)

    issues = []
    required_files = [
        "MASTER_BUILD_DOCUMENT.md",
        "HANDOFF.md",
        "CHANGELOG.md",
        "Makefile",
        "pyproject.toml",
        ".env.example",
        ".gitignore",
        "README.md",
        ".claude/INSTRUCTIONS.md",
        ".gemini/INFRASTRUCTURE_SCOPE.md",
        ".kimi/DESIGN_SCOPE.md",
    ]

    required_dirs = [
        "api/routes",
        "api/middleware",
        "api/models",
        "core",
        "knowledge",
        "infrastructure",
        "docs/architecture",
        "docs/api",
        "docs/agents",
        "docs/knowledge",
        "docs/infrastructure",
        "docs/operations",
        "tests/integration",
        "scripts",
    ]

    for f in required_files:
        path = PROJECT_ROOT / f
        if path.exists():
            print(f"  FILE  {f}: OK")
        else:
            print(f"  FILE  {f}: MISSING")
            issues.append(f"  MISSING FILE: {f}")

    for d in required_dirs:
        path = PROJECT_ROOT / d
        if path.exists():
            print(f"  DIR   {d}/: OK")
        else:
            print(f"  DIR   {d}/: MISSING")
            issues.append(f"  MISSING DIR: {d}/")

    return issues


def main():
    print("\n" + "#" * 60)
    print("# CYBER RONIN QUEST — VALIDATION REPORT")
    print(f"# Project: {PROJECT_ROOT}")
    print("#" * 60)

    all_issues = []

    knowledge_issues, knowledge_count = validate_knowledge()
    all_issues.extend(knowledge_issues)

    agent_issues, def_count = validate_agents()
    all_issues.extend(agent_issues)

    structure_issues = validate_structure()
    all_issues.extend(structure_issues)

    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print(f"  Knowledge files: {knowledge_count}/{EXPECTED_KNOWLEDGE_COUNT}")
    print(f"  Agent definitions: {def_count}/{len(ACTIVE_AGENTS)}")
    print(f"  Shared soul.md: {'✓' if (AGENTS_DIR / 'soul.md').exists() else '✗'}")
    print(f"  Issues found: {len(all_issues)}")

    if all_issues:
        print("\n  ALL ISSUES:")
        for issue in all_issues:
            print(f"    - {issue.strip()}")
        print(f"\n  RESULT: VALIDATION FAILED ({len(all_issues)} issues)")
        return 1
    else:
        print("\n  RESULT: VALIDATION PASSED")
        return 0


if __name__ == "__main__":
    sys.exit(main())
