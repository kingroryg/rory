#!/usr/bin/env python3
"""Offline CLI checks for Rory's advisory STE checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/rory/scripts/ste.py"


def run(*args, text=""):
    data = text.encode() if isinstance(text, str) else text
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=data, capture_output=True)


class SteTests(unittest.TestCase):
    def test_sentence_limits(self):
        for mode, limit in [("procedure", 20), ("description", 25)]:
            with self.subTest(mode=mode):
                sentence = "Check\n" + "the " * (limit - 2) + "switch"
                self.assertEqual(run(mode, text=sentence + ".").returncode, 0)
                result = run(mode, text="# Title\nDone.\n" + sentence + " again.")
                self.assertEqual(result.returncode, 1)
                self.assertIn(f"line 3: {limit + 1} words".encode(), result.stdout)
                self.assertIn(str(limit).encode(), result.stdout)

    def test_paragraph_limit(self):
        six = "On. Off? Ready! On. Off. Ready."
        self.assertEqual(run("description", text=six + "\n\nLast.").returncode, 0)
        self.assertEqual(run("procedure", text=six + "\nLast.").returncode, 0)
        result = run("description", text=six + "\nLast.")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"line 1: 7 sentences", result.stdout)

    def test_table_cells_have_separate_limits(self):
        table = "| Condition | Step |\n| --- | --- |\n"
        step = "Check " + "the " * 18 + "switch"
        table += f"| `test | grep ';'` | {step} |\n| Same | {step} |"
        self.assertEqual(run("procedure", text=table).returncode, 0)
        result = run("procedure", text=table[:-1] + "again |")
        self.assertIn(b"line 4: 21 words", result.stdout)

    def test_word_groups_and_literals(self):
        groups = ('high-speed A-12/B (see Fig. 3) 2.5 mm 20 °C e.g. U.S. '
                  '"Don\'t; press." ‘It’s set’ `foo; bar` [label](path;part)')
        text = "the " * 9 + groups
        self.assertEqual(run("procedure", text=text + ".").returncode, 0)
        result = run("procedure", text=text + " again.")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"line 1: 21 words", result.stdout)

    def test_markdown_blocks_and_steps(self):
        text = """---
title: Don't;
---
# Don't;
~~~~
~~~
Don't;
~~~~
```sh
Don't;
```
[ref]: https://example.org/a;b
"""
        step = "Check " + "the " * 18 + "switch"
        text += f"1. {step}\n2) {step}\n- {step}\n* {step}"
        self.assertEqual(run("procedure", text=text).returncode, 0)
        result = run("procedure", text=text + "\n   again.")
        self.assertIn(b"line 16: 21 words", result.stdout)

    def test_markdown_protects_targets_but_checks_link_text(self):
        text = """Don't;
=====
- ```text
  Don't;
  ```
- [Do not](a;(b)) use <https://example.org/a;b>.
- [Don’t](other) use the key."""
        result = run("description", text=text)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        self.assertIn(b"line 7: contraction", result.stdout)

    def test_findings_keep_source_lines_and_file(self):
        text = "The operator's key\n`has; two\nlines`\ndoesn’t work;\ndon't try."
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "prose sample.md"
            path.write_bytes(text.encode())
            result = run("description", str(path))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(path.read_bytes(), text.encode())
        self.assertEqual(len(result.stdout.splitlines()), 3)
        self.assertIn(b"line 4: contraction", result.stdout)
        self.assertIn(b"line 4: semicolon", result.stdout)
        self.assertIn(b"line 5: contraction", result.stdout)

    def test_input_errors(self):
        for result in [run(), run("auto"), run("description"), run("procedure", str(SCRIPT / "missing")),
                       run("description", text=b"\xff"), run("procedure", text=b"binary\0data")]:
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)
            self.assertIn(b"error:", result.stderr)
            self.assertNotIn(b"Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
