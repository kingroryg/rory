"""Offline structural checks for the single, portable skill. Uses only Python 3."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "rory"
LIBRARY = SKILL / "library"
ENTRY = SKILL / "SKILL.md"
errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def local_links(file):
    text = file.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)]+)\)", text):
        url = urlsplit(link)
        if url.scheme or not url.path or url.path.startswith("/"):
            continue
        target = (file.parent / unquote(url.path)).resolve()
        boundary = SKILL if SKILL in file.parents else ROOT
        check(boundary in target.parents, f"{file.name} leaves its package via {link}")
        check(target.exists(), f"Missing link in {file.relative_to(ROOT)} to {link}")
        yield target


check(list((ROOT / "skills").rglob("SKILL.md")) == [ENTRY], "Expected only skills/rory/SKILL.md")
header = ENTRY.read_text(encoding="utf-8").split("---\n", 2)[1]
check(bool(re.search(r"^name: rory$", header, re.M)), "Invalid skill name")
check(bool(re.search(r'^description: ".{1,1024}"$', header, re.M)), "Invalid description")
check("allow_implicit_invocation: true" in (SKILL / "agents/openai.yaml").read_text(), "Implicit invocation disabled")

edges = {}
for file in [ROOT / "README.md", *SKILL.rglob("*")]:
    check(not file.is_symlink(), f"Symlinks do not travel with the skill: {file}")
    if not file.is_file():
        continue
    check(file.suffix in {".md", ".yaml", ".yml", ".LICENSE"} or file.name == "LICENSE",
          f"Unexpected file in package: {file}")
    check(file.stat().st_size > 0 and not file.stat().st_mode & 0o111, f"Empty or executable: {file}")
    if file.suffix == ".md":
        edges[file] = set(local_links(file))

# Walk from the entry point without relying on the README or attribution links.
reachable = set()
todo = [ENTRY]
while todo:
    item = todo.pop()
    if item not in reachable:
        reachable.add(item)
        todo.extend(edges.get(item, ()))

guides = set((SKILL / "references").glob("*.md"))
check(len(guides) == 5, "Expected five workflows")
check(guides <= edges[ENTRY], "Every workflow must be directly accessible from SKILL.md")
marketing = set((LIBRARY / "marketing").glob("*/prompt.md"))
check(len(marketing) == 45, "Check the documented Marketing Skills count")
for prompt in marketing | set(LIBRARY.glob("*/*.md")):
    if prompt.name != "NOTICE.md":
        check(prompt in reachable, f"Unreachable prompt: {prompt.relative_to(ROOT)}")

sources = SKILL / "SOURCES.md"
for collection in LIBRARY.iterdir():
    check(collection / "LICENSE" in edges[sources], f"Uncredited collection: {collection.name}")
check(len(re.findall(r"/tree/[0-9a-f]{40}/", sources.read_text())) >= 6, "Missing pinned revisions")

if errors:
    raise SystemExit("\n".join(errors))
print(f"Verified one skill, {len(guides)} workflows, {len(marketing)} marketing prompts and all local Markdown links.")
