#!/usr/bin/env python3
"""Build or compare Rory packages from local, pinned source trees. No source code is run."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from marketing import marketing_file

PACKAGES = Path(__file__).resolve().parents[1] / "skills/rory/packages"
# GitHub repository, revision, selected directories (trailing slash) or files.
SOURCES = {
    "engineering": ("obra/superpowers", "522986dabe61efd8bee711a6ffe30df679cf6195",
                    ("skills/", "hooks/", "scripts/", "docs/", "index.js", "package.json")),
    "design": ("pbakaus/impeccable", "b89cc62a57037d740d3ce172e12340b1b0a2dac2",
               (".agents/skills/impeccable/", ".claude/skills/impeccable/", ".claude/agents/",
                ".codex/hooks.json", ".claude/settings.json", "NOTICE.md")),
    "craft": ("Leonxlnx/taste-skill", "bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb", ("skills/",)),
    "marketing": ("coreyhaines31/marketingskills", "90606af73c0848bc7d86e011a2e305c83961e0b3",
                  ("skills/", "tools/", "partners.json")),
    "editorial": ("petergyang/no-ai-slop", "000650b156983f5159695b441477f4e63b25dc85",
                  ("skills/", "agents/", "assets/")),
    "defense": ("trailofbits/skills", "c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5",
                ("plugins/modern-python/", "plugins/modern-cpp/", "plugins/cvss-scoring/",
                 "plugins/devcontainer-setup/")),
    "research": ("Companion-Inc/feynman", "2d2eaae488dd81e34aee34b1f8b5d2611f61722b",
                 (".feynman/SYSTEM.md", ".feynman/agents/", "skills/alpha-research/",
                  "skills/deep-research/", "skills/literature-review/", "skills/source-comparison/",
                  "skills/eli5/", "skills/pdf-explore/", "skills/paper-writing/", "skills/research-review/",
                  "skills/paper-code-audit/", "skills/replication/", "skills/ml-training-recipe/",
                  "skills/autoresearch/", "prompts/deepresearch.md", "prompts/lit.md", "prompts/compare.md",
                  "prompts/summarize.md", "prompts/draft.md", "prompts/review.md", "prompts/audit.md",
                  "prompts/replicate.md", "prompts/recipe.md", "prompts/autoresearch.md")),
}
# Each additional checkout lives in its own subdirectory of the parent bundle.
ADDITIONAL_SOURCES = {
    "editorial": {
        "voice": ("blader/humanizer", "772ddef05eaca885ea74a24eb3ff56c96a200a3b",
                  ("SKILL.md", "agents/", "assets/", "tests/edits.md")),
    },
}
PHOTOS = "skills/taste-skill/assets/photos/img/"
CATALOG = "skills/marketing-loops/references/loop-catalog.md"


def checked_tree(source, repo, rev, local):
    if local:
        tree = json.loads(source.read_bytes())
    else:
        tree = json.loads(subprocess.check_output(
            ["gh", "api", f"repos/{repo}/git/trees/{rev}?recursive=1"]))
    if tree["sha"] != rev or tree["truncated"]:
        raise ValueError(f"Incomplete or incorrect tree for {repo}")
    return {item["path"]: item for item in tree["tree"] if item["type"] == "blob"}


def files(root, entries, selections):
    for path, entry in sorted(entries.items()):
        if path != "LICENSE" and not any(path.startswith(s) if s.endswith("/") else path == s
                                        for s in selections):
            continue
        if path.startswith("skills/reverse-engineer-marketing/"):
            continue
        source = root / path
        data = source.readlink().as_posix().encode() if source.is_symlink() else source.read_bytes()
        if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != entry["sha"]:
            raise ValueError(f"Source mismatch at {source}")
        mode = entry["mode"]
        # Store two sibling shim aliases as ordinary files. Extraction never creates links.
        if mode == "120000":
            if path not in ("plugins/modern-python/hooks/shims/pip3",
                            "plugins/modern-python/hooks/shims/python3") or data not in (b"pip", b"python"):
                raise ValueError(f"Unexpected link at {path}")
            data = source.with_name(data.decode()).read_bytes()
            mode = "100755"
        if path == CATALOG:
            start = data.index(b"### The growth-move watch loop")
            end = data.index(b"### The backlink-prospecting loop", start)
            data = data[:start] + data[end:]
        if mode not in ("100644", "100755"):
            raise ValueError(f"Bad mode in {path}")
        yield path, data, mode, entry["sha"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(name, location, offline, output):
    sources = {"": SOURCES[name], **ADDITIONAL_SOURCES.get(name, {})}
    metadata, inputs = {}, []
    for prefix, (repo, rev, selections) in sources.items():
        key = prefix or name
        tree = checked_tree(location / f"{key}-tree.json", repo, rev, offline)
        inputs.append((prefix, location / f"{key}-sources", tree, selections))
        metadata[prefix] = {"repository": repo, "revision": rev}
    prompts = {}
    instructions = {}
    parts = [name] + (["photographs"] if name == "craft" else [])
    archives = {}
    for part in parts:
        target = output / (part + ".zip")
        with ZipFile(target, "w") as z:
            for prefix, root, tree, selections in inputs:
                subset = {p: e for p, e in tree.items() if p.startswith(PHOTOS) == (part == "photographs")}
                for path, data, mode, sha in files(root, subset, selections):
                    if name == "marketing":
                        data = marketing_file(path, data)
                    if prefix:
                        path = f"{prefix}/{path}"
                    if path.endswith("/SKILL.md"):
                        packaged = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
                        prompts[path] = {"git_blob": packaged, "sha256": digest(data)}
                        if packaged != sha:
                            prompts[path]["source_git_blob"] = sha
                    elif name == "research" and path.endswith(".md"):
                        instructions[path] = {"git_blob": sha, "sha256": digest(data)}
                    info = ZipInfo(path)
                    info.create_system = 3
                    info.external_attr = int(mode, 8) << 16
                    z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)
            count = len(z.infolist())
        archives[target.name] = {"sha256": digest(target.read_bytes()), "files": count}
    print(name, len(prompts), "prompts,", sum(a["files"] for a in archives.values()), "files")
    result = metadata.pop("")
    if metadata:
        result["additional_sources"] = metadata
    if instructions:
        result["instructions"] = instructions
    return {**result, "archives": archives, "prompts": prompts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("location", type=Path, help="Directory containing <workflow>-sources/ roots")
    parser.add_argument("--offline", action="store_true", help="Use saved gh api <workflow>-tree.json files")
    parser.add_argument("--check", action="store_true", help="Compare files and modes without writing packages")
    parser.add_argument("--only", choices=SOURCES, help="Build or check just one workflow")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        names = [args.only] if args.only else SOURCES
        manifest = {n: build(n, args.location, args.offline, out) for n in names}
        if args.check or args.only:
            current = json.loads((PACKAGES / "manifest.json").read_bytes())
            available = current.keys() if args.check else current.keys() | manifest.keys()
            if available != SOURCES.keys():
                raise ValueError("Workflow list changed. Run a complete build.")
        if args.check:
            for n, item in manifest.items():
                for key in ("repository", "revision", "additional_sources", "prompts", "instructions"):
                    if current[n].get(key) != item.get(key):
                        raise ValueError(f"{n} {key} changed")
                if item["archives"].keys() != current[n]["archives"].keys():
                    raise ValueError(f"{n} archive list changed")
                for filename, built in item["archives"].items():
                    pinned = current[n]["archives"][filename]
                    if (digest((PACKAGES / filename).read_bytes()) != pinned["sha256"]
                            or built["files"] != pinned["files"]):
                        raise ValueError(f"{filename} digest or file count changed")
                    # Compression may vary by platform. Compare uncompressed bytes.
                    with ZipFile(out / filename) as a, ZipFile(PACKAGES / filename) as b:
                        if a.namelist() != b.namelist():
                            raise ValueError(f"{filename} file list changed")
                        for p in a.namelist():
                            if a.getinfo(p).external_attr != b.getinfo(p).external_attr or a.read(p) != b.read(p):
                                raise ValueError(f"{filename} {p} changed")
            return
        if args.only:
            manifest = {**current, **manifest}
        PACKAGES.mkdir(parents=True, exist_ok=True)
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        for file in out.iterdir():
            (PACKAGES / file.name).write_bytes(file.read_bytes())


if __name__ == "__main__":
    main()
