#!/usr/bin/env python3
"""Verify local Rory bundles and resolve a workflow's original resource paths."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
from zipfile import BadZipFile, ZipFile

PACKAGES = Path(__file__).resolve().parent.parent / "packages"
DESIGN = {"codex": ".agents/skills/impeccable", "claude": ".claude/skills/impeccable"}


def digest_file(file):
    h = hashlib.sha256()
    for block in iter(lambda: file.read(1024 * 1024), b""):
        h.update(block)
    return h.hexdigest()


def entries(bundle):
    seen = set()
    required = {**bundle["prompts"], **bundle.get("instructions", {})}
    for name, expected in bundle["archives"].items():
        if Path(name).name != name or not name.endswith(".zip"):
            raise ValueError("Invalid package name")
        with (PACKAGES / name).open("rb") as raw:
            if digest_file(raw) != expected["sha256"]:
                raise ValueError(f"Checksum mismatch in {name}. Reinstall Rory.")
            with ZipFile(raw) as archive:
                if len(archive.infolist()) != expected["files"]:
                    raise ValueError(f"Incomplete package {name}")
                for item in archive.infolist():
                    path = item.filename
                    mode = item.external_attr >> 16
                    if (set(path.split("/")) & {"", ".", ".."} or "\\" in path or ":" in path
                            or mode not in (0o100644, 0o100755) or path in seen):
                        raise ValueError(f"Unsafe or duplicate entry in {name}")
                    seen.add(path)
                    data = archive.read(item)
                    if path.endswith("/SKILL.md") or path in required:
                        prompt = required.get(path, {})
                        if hashlib.sha256(data).hexdigest() != prompt.get("sha256"):
                            raise ValueError(f"Unexpected prompt in {name}")
                    yield Path(path), data, stat.S_IMODE(mode)
    if not seen.issuperset(required):
        raise ValueError("Missing workflow prompt")


def check_cache(bundle, target):
    if target.is_symlink() or not target.is_dir():
        raise ValueError("Invalid cache directory. Set RORY_CACHE to a private, empty directory.")
    dirs = {target}
    for path, data, mode in entries(bundle):
        file = target / path
        parent = file.parent
        while parent not in dirs:
            if parent.is_symlink() or not parent.is_dir():
                raise ValueError("Invalid cache path. Set RORY_CACHE to a private, empty directory.")
            dirs.add(parent)
            parent = parent.parent
        if (file.is_symlink() or not file.is_file() or file.read_bytes() != data
                or (os.name != "nt" and file.stat().st_mode & 0o111 != mode & 0o111)):
            raise ValueError("Cache contents changed. Set RORY_CACHE to a new directory and retry.")


def prepare(name, bundle, host):
    base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    cache = Path(os.environ.get("RORY_CACHE") or base / "rory").expanduser().resolve()
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = hashlib.sha256(json.dumps(bundle, sort_keys=True).encode()).hexdigest()
    target = cache / f"{name}-{key}"
    if not target.exists():
        # Publish a complete tree atomically, even during simultaneous first use.
        with tempfile.TemporaryDirectory(dir=cache) as scratch:
            staging = Path(scratch) / "source"
            for path, data, mode in entries(bundle):
                file = staging / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
                file.chmod(mode)
            try:
                staging.rename(target)
            except OSError:
                if not target.is_dir():
                    raise
                check_cache(bundle, target)
    else:
        check_cache(bundle, target)
    return target / DESIGN[host] if name == "design" else target


def main():
    manifest = json.loads((PACKAGES / "manifest.json").read_bytes())
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("verify", help="Check all local files and prompt hashes without extracting")
    parser = commands.add_parser("prepare", help="Print the absolute resource directory")
    parser.add_argument("workflow", choices=manifest)
    parser.add_argument("--host", choices=DESIGN, help="Required for Design")
    args = cli.parse_args()
    if args.command == "verify":
        for name, bundle in manifest.items():
            count = sum(1 for _ in entries(bundle))
            extra = len(bundle.get("instructions", {}))
            detail = f"  {extra} supporting prompts" if extra else ""
            print(f"{name}  {len(bundle['prompts'])} skill files{detail}  {count} files total")
    else:
        if args.workflow == "design" and not args.host:
            parser.error("Design needs --host codex or --host claude")
        print(prepare(args.workflow, manifest[args.workflow], args.host))


if __name__ == "__main__":
    try:
        main()
    except (OSError, BadZipFile, ValueError, KeyError) as error:
        raise SystemExit(f"Rory could not load the workflow. {error}")
