#!/usr/bin/env python3
"""Flag likely STE Issue 9 length and punctuation problems. This cannot certify compliance."""
import argparse
from pathlib import Path
import re
import sys

LIMITS = {"procedure": 20, "description": 25}
ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?")
LITERAL = re.compile(
    r"(`+).+?\1(?!`)|“[^”]*”|‘.*?’(?!\w)|\"[^\"]*\"|(?<!\w)'.*?'(?!\w)"
    r"|<https?://[^>]+>|https?://\S*[\w/#=-]", re.S)
CONTRACTION = re.compile(
    r"\b(?:\w+n['’]t|\w+['’](?:d|m|ll|re|ve)|"
    r"(?:he|she|it|here|there|that|what|when|where|who|why|how|let)['’]s)\b", re.I)
GROUP = re.compile(
    r"\((?:[^()]|\([^()]*\))*\)"                   # Parenthetical with one nested level
    r"|\b(?:(?:[a-z]\.){2,}|(?:fig|ref|no|dr|mr|ms|mrs|eq|pt|vs)\.)(?=\s)"
    r"|\b\d+(?:[.,/]\d+)*\s+(?:°\s*[CF]|[cmkµuGT]?(?:m[²³]?|g|l|s|V|A|W|Hz|Pa|N|J|B)"
    r"|lb|oz|ft|in|psi|rpm|min|hr|h|mmHg|bar|%|°|(?:second|minute|hour|volt|degree)s?)(?!\w)", re.I)


def paragraphs(text):
    """Group soft wraps and start a new paragraph for each list item."""
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() in ("---", "..."):
                lines[:i + 1] = [""] * (i + 1)
                break

    block, fence = [], ""
    for number, raw in enumerate(lines + [""], 1):
        line = raw.strip()
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = ""
            continue
        item = ITEM.match(line)
        if item:
            line = line[item.end():]
        opener = re.match(r"`{3,}|~{3,}", line)
        if opener:
            fence = opener.group()
            line = ""
        if re.fullmatch(r"=+|-{3,}", line):
            if block and not ITEM.match(lines[start - 1].strip()):
                block.clear()  # Underlined heading
            line = ""
        if re.match(r"#{1,6}(?:\s|$)|\[[^]]+\]:\s|_{3,}$|\*{3,}$", line):
            line = ""
        row = line.startswith("|") and line.endswith("|") and len(line) > 1
        if block and (not line or item or row):
            yield start, "\n".join(block)
            block = []
        if row:
            # A command can contain a pipe. Protect it before separating cells.
            for cell in re.split(r"(?<!\\)\|", LITERAL.sub(one_word, line[1:-1])):
                if cell.strip():
                    yield number, cell.strip()
            continue
        if line:
            if not block:
                start = number
            block.append(line)


def one_word(match):
    # Keep source line numbers for diagnostics after a span crosses a soft wrap.
    return "X" + "\n" * match.group().count("\n")


def check(text, mode):
    limit = LIMITS[mode]
    for start, paragraph in paragraphs(text):
        prose = re.sub(r"(?<=\])\((?:[^()\n]|\([^()\n]*\))*\)", "", paragraph)
        prose = LITERAL.sub(one_word, prose)
        for number, line in enumerate(prose.splitlines(), start):
            for match in CONTRACTION.finditer(line):
                yield number, f"contraction {match.group()}"
            if ";" in line:
                yield number, "semicolon"

        sentences = 0
        number = start
        for part in re.split(r"[.!?]+(?=\s|$)", GROUP.sub(one_word, prose)):
            words = sum(bool(re.search(r"\w", token)) for token in part.split())
            if words:
                sentences += 1
            if words > limit:
                leading = part[:len(part) - len(part.lstrip())]
                yield number + leading.count("\n"), f"{words} words in sentence (limit {limit})"
            number += part.count("\n")
        if mode == "description" and sentences > 6:
            yield start, f"{sentences} sentences in paragraph (limit 6)"


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     epilog="Exit 0 for no flags, 1 for findings, 2 for input errors.")
    parser.add_argument("mode", choices=LIMITS)
    parser.add_argument("file", nargs="?", type=Path, help="UTF-8 prose (default stdin)")
    args = parser.parse_args()
    try:
        data = args.file.read_bytes() if args.file else sys.stdin.buffer.read()
        text = data.decode("utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    if not text.strip() or "\0" in text:
        parser.error("expected nonempty UTF-8 prose")

    findings = sorted(check(text, args.mode))
    for number, reason in findings:
        print(f"line {number}: {reason}")
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
