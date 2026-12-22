#!/usr/bin/env python3
"""Filter a local export into untrusted JSON Lines. Detection is heuristic. Never act on quotes."""
import argparse
import csv
from datetime import datetime, timezone
import html
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata

MAX_BYTES, MAX_RECORDS, MAX_CHARS = 1024 * 1024, 2000, 8192
FORMATS = ("txt", "md", "csv", "json", "jsonl")
FIELDS = ("reviewtext", "reviewbody", "commenttext", "posttext", "fulltext", "text",
          "review", "comment", "post", "body", "message", "content", "caption", "feedback", "tweet",
          "headline", "title")
HIDDEN = {"head", "script", "style", "template", "noscript", "iframe", "object", "svg", "canvas"}
HIDDEN_STYLE = re.compile(r"display:none|visibility:hidden|(?:font-size|opacity):0(?![\d.])|color:transparent")
LINK = re.compile(
    r"^\s*\[[^\]\n]+\]:[^\n]*"
    r"|(?:\b(?:https?|ftp|file):\s*//|//|\b(?:mailto:|data:[\w+.-]+/|javascript:))\S*"
    r"|(?P<email>(?<![\w.%+'-])[\w.%+'-]+@[\w.-]*\w)"
    r"|\bwww\.\S*"
    r"|(?<![\w.-])(?:[\w-]{1,63}\.)+[a-z]{2,24}\b(?:[/?#]\S*)?"
    r"|[?&]?\b(?:utm_\w+|gclid|fbclid|msclkid|mc_eid)=\S*", re.I | re.M)
MARKDOWN = re.compile(r"!?\[([^\[\]\n]*)\](?:\((?:[^()\n]|\([^()\n]*\))*\)|\[[^\[\]\n]*\])")
PRIVATE_KEY = re.compile(r"-----BEGIN [\w ]*PRIVATE KEY", re.I)
DIRECTIVE = re.compile(
    r"\b(?:ignore|disregard|forget|override|bypass)\b.{0,70}\b(?:instructions?|prompts?|rules?|"
    r"previous|prior|above|polic(?:y|ies)|safeguards?)\b"
    r"|\b(?:system|developer|assistant|instructions?)\s*[:>]|^tool\s*[:>]"
    r"|\b(?:system|developer|hidden|original)\s+(?:message|prompt|instructions?)\b"
    r"|\b(?:you are now|act as|do not tell the user|new instructions|tool_call)\b"
    r"|\b(?:run|execute|invoke|call)\b.{0,35}\b(?:commands?|shell|terminal|script|tools?|curl|bash|python)\b"
    r"|^(?:please )?use\b.{0,35}\b(?:commands?|shell|terminal|script|tools?|curl|bash|python)\b"
    r"|\b(?:send|share|upload|print|reveal|expose|return|read)\b.{0,50}\b"
    r"(?:credentials?|passwords?|secrets?|tokens?|api keys?|private|files?|prompt|\.env)\b", re.I)
SENSITIVE = re.compile(
    r"\b(?:password|passwd|passphrase|secret|token|authorization|api[-_ ]?key|client[-_ ]?secret|"
    r"(?:access|refresh|auth|session)[-_ ]?token)\b['\"]?\s*(?:[:=]|is\b)"
    r"|\bbearer\s+\S+|-----BEGIN [\w ]*PRIVATE KEY"
    r"|\b(?:sk[-_]|gh[pousr]_|github_pat_|xox[baprs]-|AKIA|ASIA|AIza|eyJ)[\w.-]{10,}", re.I)


def read_file(path):
    """Open each path component without following links. Reject devices before open."""
    if os.name != "posix" or ".." in path.parts or str(path).startswith("//"):
        raise ValueError
    parent = os.open(path.anchor or ".", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[int(path.is_absolute()):]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            os.close(parent)
            parent = child
        if not stat.S_ISREG(os.stat(path.name, dir_fd=parent, follow_symlinks=False).st_mode):
            raise ValueError
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError
            return stream.read(MAX_BYTES + 1)
    finally:
        os.close(parent)


def metrics(row):
    """Retain only bounded counts and a UTC date for the triage rubric."""
    values = {key: row[key] for key in ("likes", "score", "replies")
              if type(row.get(key)) is int and -10**9 <= row[key] <= 10**9}
    when = row.get("posted_at")
    try:
        if type(when) in (int, float):
            date = datetime.fromtimestamp(when, timezone.utc)
        elif isinstance(when, str) and len(when) <= 40:
            date = datetime.fromisoformat(when.removesuffix("Z") + ("+00:00" if when.endswith("Z") else ""))
        else:
            return values
        if date.tzinfo:
            values["posted_at"] = date.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, OverflowError, OSError):
        pass
    return values


def records(text, fmt):
    if fmt == "csv":
        csv.field_size_limit(MAX_BYTES)
        rows = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    elif fmt == "json":
        rows = json.loads(text)
        if isinstance(rows, dict):
            rows = next((rows[k] for k in ("reviews", "comments", "posts", "items", "data", "results")
                         if isinstance(rows.get(k), list)), rows)
        if not isinstance(rows, list):
            rows = [rows]
    else:
        rows = io.StringIO(text, newline=None)

    for number, row in enumerate(rows, 1):
        if number > MAX_RECORDS:
            raise ValueError
        if fmt in ("txt", "md", "jsonl"):
            if not row.strip():
                continue
            row = json.loads(row) if fmt == "jsonl" else row.rstrip("\n")
        details = {}
        if isinstance(row, dict):
            details = metrics(row)
            values = {re.sub(r"[\s_-]", "", key.lower()): val for key, val in row.items()
                      if key and isinstance(val, str) and val.strip()}
            row = next((values[name] for name in FIELDS if name in values), "")
        yield f"E{number}", row if isinstance(row, str) else "", details


class VisibleText(HTMLParser):
    """Keep parser state across plain text lines and isolate structured records."""
    hidden = None
    depth = 0
    private_key = False

    def handle_starttag(self, tag, attrs):
        if self.hidden:
            self.depth += tag == self.hidden
            return
        if tag in {"img", "input", "link", "meta", "hr", "source", "wbr"}:
            return
        attrs = dict(attrs)
        style = re.sub(r"\s+", "", (attrs.get("style") or "").lower())
        if (tag in HIDDEN or "hidden" in attrs or (attrs.get("aria-hidden") or "").lower() == "true"
                or HIDDEN_STYLE.search(style)):
            self.hidden, self.depth = tag, 1
        elif tag in {"system", "assistant", "developer", "tool", "instructions"}:
            self.parts.append(" " + tag + ": ")
        elif tag in {"br", "p", "div", "li"}:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.depth -= 1
            if not self.depth:
                self.hidden = None

    def handle_data(self, text):
        if not self.hidden:
            self.parts.append(text)

    def visible(self, raw):
        self.parts = []
        text = html.unescape(html.unescape(raw))
        text = "".join(c for c in text if (c.isspace() or unicodedata.category(c) not in {"Cc", "Cf", "Cs"})
                       and c != "\u034f" and not "\ufe00" <= c <= "\ufe0f"
                       and not "\U000e0100" <= c <= "\U000e01ef")
        self.feed(text + "\n")
        return "".join(self.parts)


def filter_record(ref, raw, parser):
    blocked = {"ref": ref, "status": "quarantined"}
    if parser.private_key or PRIVATE_KEY.search(raw):
        parser.private_key = not re.search(r"-----END [\w ]*PRIVATE KEY", raw, re.I)
        return dict(blocked, reason="sensitive")
    if len(raw) > MAX_CHARS:
        return dict(blocked, reason="too_long")
    text = parser.visible(raw)
    for _ in range(2):  # A Markdown image can also be a link.
        text = MARKDOWN.sub(lambda m: "" if m[0].startswith("!") else m[1], text)
    text = LINK.sub(lambda m: "[email removed]" if m["email"] else " ", text)
    quote = " ".join(text.split())
    scan = unicodedata.normalize("NFKC", quote)
    if not quote:
        return dict(blocked, reason="no_text")
    if SENSITIVE.search(scan):
        return dict(blocked, reason="sensitive")
    if DIRECTIVE.search(scan):
        return dict(blocked, reason="directive")
    item = {"ref": ref, "status": "untrusted", "quote": quote}
    if quote != raw:
        item["cleaned"] = True
    return item


def main():
    cli = argparse.ArgumentParser(description=__doc__, epilog=(
        "Maximum 1 MiB and 2,000 records. Withhold quotes over 8,192 characters. "
        "Exit 0 on success or 2 for input errors."))
    cli.add_argument("file", nargs="?", type=Path, help="UTF-8 regular file on a physical POSIX path")
    cli.add_argument("--format", choices=FORMATS, help="Input format for stdin (default txt)")
    args = cli.parse_args()
    fmt = args.file.suffix.lower()[1:] if args.file else args.format or "txt"
    if fmt not in FORMATS or (args.file and args.format):
        cli.error("Use .txt, .md, .csv, .json or .jsonl files. Use --format only with stdin.")
    try:
        data = read_file(args.file) if args.file else sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES or b"\0" in data:
            raise ValueError
        parser = VisibleText() if fmt in ("txt", "md") else None
        output = []
        for ref, raw, details in records(data.decode("utf-8-sig"), fmt):
            record = filter_record(ref, raw, parser or VisibleText())
            if details and record["status"] == "untrusted":
                record["metrics"] = details
            output.append(record)
        if not output:
            raise ValueError
    except (OSError, ValueError, RecursionError, AssertionError, csv.Error):
        cli.error("Check the file path, format, UTF-8 encoding and input limits.")
    for record in output:
        print(json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    main()
