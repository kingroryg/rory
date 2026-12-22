"""Run offline checks, or refresh the handbook contents with --index."""

import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "rory"
ENTRY = SKILL / "SKILL.md"
BOOK = SKILL / "HANDBOOK.md"
SOURCES = SKILL / "SOURCES.md"


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def headings(body):
    """Return chapter and section locations, ignoring code and example headings."""
    fence = None
    for number, line in enumerate(body.splitlines(), 1):
        marker = re.match(r"^ *(`{3,}|~{3,})", line)
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1].startswith(fence):
                fence = None
        elif not fence and line.startswith("# "):
            yield number, line[2:].upper()
        elif not fence and line.startswith("## "):
            yield number, "  " + line[3:]
    check(not fence, "Unclosed code block in handbook")


def check_book(refresh):
    text = BOOK.read_text(encoding="utf-8")
    header, content = text.split("## Contents by line\n\n```text\n", 1)
    header += "## Contents by line\n\n```text\n"
    _, body = content.split("\n```\n\n", 1)
    topics = list(headings(body))
    check(len(topics) > 0, "Missing handbook topics")
    offset = len(header.splitlines()) + len(topics) + 2
    index = "\n".join(f"{line + offset:>5}  {label}" for line, label in topics)
    expected = header + index + "\n```\n\n" + body
    if refresh and expected != text:
        BOOK.write_text(expected, encoding="utf-8")
    else:
        check(expected == text, "Refresh the handbook with python3 tests/check.py --index")
    return len(topics)


def check_links(file):
    urls = re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8"))
    for url in urls:
        parsed = urlsplit(url)
        if parsed.scheme or not parsed.path or parsed.path.startswith("/"):
            continue
        dest = (file.parent / unquote(parsed.path)).resolve()
        boundary = SKILL if SKILL in file.parents else ROOT
        check(boundary in dest.parents and dest.exists(), f"Bad link in {file.name} to {url}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", action="store_true", help="Rebuild the handbook topic index")
    args = parser.parse_args()
    check(list((ROOT / "skills").rglob("SKILL.md")) == [ENTRY], "Expected a single skill")
    text = ENTRY.read_text(encoding="utf-8")
    _, header, body = text.split("---\n", 2)
    check("name: rory" in header.splitlines(), "Invalid skill name")
    check(re.search(r'^description: ".{1,1024}"$', header, re.M), "Invalid description")
    check(len(text.splitlines()) < 500, "Keep the main skill under 500 lines")
    check("allow_implicit_invocation: true" in (SKILL / "agents/openai.yaml").read_text(),
          "Check Codex implicit invocation")
    for marker in ("AGENTS.md", "CLAUDE.md", "spawn_agent", "Explore", "sequentially",
                   "Red.", "Green.", "Refactor.", "Critique", "Detect only.", "A/B",
                   "regression assertion", "Deliver one result"):
        check(marker in body, f"Missing native behavior: {marker}")
    for old in ("library/", "references/", "prompt.md", "open the specific local prompts"):
        check(old not in body.lower(), f"Unexpected dependency: {old}")
    check(not re.search(r"\]\([^)]+\.md", body), "Keep operating instructions self-contained")
    check(set(SKILL.rglob("*.md")) == {ENTRY, BOOK, SOURCES}, "Unexpected additional prompt files")
    for path in SKILL.rglob("*"):
        check(not path.is_symlink(), f"Unexpected symlink: {path}")
        if path.is_file():
            check(path.suffix in {".md", ".yaml", ".LICENSE", ".NOTICE"}, f"Unexpected file: {path}")
            check(path.stat().st_size and not path.stat().st_mode & 0o111, f"Empty or executable: {path}")
    topics = check_book(args.index)
    for file in (ROOT / "README.md", ENTRY, BOOK, SOURCES):
        check_links(file)
    notes = SOURCES.read_text(encoding="utf-8")
    for license_file in (SKILL / "licenses").iterdir():
        check(license_file.name in notes, f"Uncredited source: {license_file.name}")
    check(len(set(re.findall(r"/tree/([0-9a-f]{40})", notes))) >= 7, "Missing source revisions")
    print(f"Verified one self-contained skill, both hosts, {topics} handbook entries and source links.")


if __name__ == "__main__":
    main()
