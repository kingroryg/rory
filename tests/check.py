#!/usr/bin/env python3
"""Offline packaging, dispatch and cache regression checks. Run from any directory."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/rory"
PACKAGES = SKILL / "packages"
MANIFEST = json.loads((PACKAGES / "manifest.json").read_bytes())
COUNTS = {"engineering": 15, "design": 2, "craft": 17, "marketing": 52, "editorial": 2,
          "defense": 4, "research": 12}
MARKETING_ORIGINALS = {
    "skills/ad-creative/SKILL.md": "033a5c512d4d5141d44ff6ab4736be71272d9c2c",
    "skills/influencer-marketing/SKILL.md": "aa129f4f20c31430b3e5b523d9494dc6a3053bb0",
    "skills/public-relations/SKILL.md": "f42a9678f707f75b03fe299e3f7d3924648ec888",
}
sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / "scripts"))
import rory
from codex_briefs import check_handoffs


def route(name):
    return (SKILL / f"workflows/{name}.md").read_text()


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rory scratch ")
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.env = dict(os.environ, RORY_CACHE=str(self.work / "test cache"))

    def load(self, *args, fail=False):
        result = subprocess.run([sys.executable, str(SKILL / "scripts/rory.py"), "prepare", *args],
                                cwd=self.work, env=self.env, capture_output=True, text=True)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        directory = Path(result.stdout.strip())
        self.assertTrue(directory.is_absolute() and directory.is_dir())
        return directory

    def test_one_public_skill(self):
        self.assertEqual(list((ROOT / "skills").rglob("SKILL.md")), [SKILL / "SKILL.md"])
        main = (SKILL / "SKILL.md").read_text()
        self.assertTrue(main.startswith("---\nname: rory\n"))
        self.assertNotRegex(main.lower(), r"superpowers|impeccable|taste-skill|no-ai-slop|humanizer|trailofbits|feynman")
        for n in COUNTS:
            file = "marketing" if n == "editorial" else n
            self.assertIn(f"workflows/{file}.md", main)
            self.assertIn(f"prepare {n}", route(file))
        self.assertIn("allow_implicit_invocation: true", (SKILL / "agents/openai.yaml").read_text())

    def test_research_workflows(self):
        workflow = route("research")
        folder = self.load("research", "--host", "codex")
        self.assertEqual(folder, self.load("research", "--host", "claude"))
        names = "deepresearch lit review audit compare draft summarize replicate recipe autoresearch".split()
        files = {f"prompts/{name}.md" for name in names}
        roles = "researcher writer verifier reviewer".split()
        files.update(f".feynman/agents/{name}.md" for name in roles)
        files.add(".feynman/SYSTEM.md")
        hashes = MANIFEST["research"]["instructions"]
        self.assertEqual(set(hashes), files)
        for name in files:
            data = (folder / name).read_bytes()
            self.assertEqual(sha256(data).hexdigest(), hashes[name]["sha256"])
            self.assertEqual(sha1(b"blob %d\0" % len(data) + data).hexdigest(), hashes[name]["git_blob"])
        for path in folder.glob("skills/*/SKILL.md"):
            self.assertIn(path.parent.name, workflow)
            for launch in re.findall(r"Run the `/([a-z]+)`", path.read_text()):
                self.assertIn(f"prompts/{launch}.md", files)
                self.assertRegex(workflow, rf"{re.escape(path.parent.name)}.*prompts/{launch}\.md")
        for name in names:
            self.assertIn(f"prompts/{name}.md", workflow)
        self.assertIn("(technical-english.md)", workflow)
        self.assertIn("spawn_agent", workflow)
        self.assertIn("Claude Code", workflow)
        self.assertIn("$Q/.feynman/agents/<role>.md", workflow)
        self.assertIn("writer.md", workflow)

    def test_research_dispatch(self):
        folder = self.load("research")
        main = (SKILL / "SKILL.md").read_text()
        self.assertIn('scripts/rory.py" research', main)
        for mode, skill, prompt, stages in (
                ("compare", "source-comparison", "compare", "verifier"),
                ("broad", "source-comparison", "compare", "researcher -> verifier"),
                ("brief", "deep-research", "deepresearch", "researchers -> verifier -> reviewer")):
            with self.subTest(mode=mode):
                result = self.research(mode)
                for text in (route("technical-english"), route("research"),
                             (folder / ".feynman/SYSTEM.md").read_text(),
                             (folder / f"skills/{skill}/SKILL.md").read_text(),
                             (folder / f"prompts/{prompt}.md").read_text()):
                    self.assertEqual(result.count(text), 1)
                dispatch = result.split("## Required native calls")[-1]
                self.assertIn("aggregate reports", result)
                self.assertIn("requested deliverable", result)
                self.assertEqual(dispatch.splitlines()[2], f"Mode {mode}. Required order: {stages}.")
                self.assertIn("general-purpose", dispatch)
                self.assertIn("spawn_agent", dispatch)
                self.assertLess(len(result.encode()), 30000)
        self.assertFalse((self.work / "outputs").exists())

    def test_research_worker_reads_only_assigned_role(self):
        folder = self.load("research")
        for name in ("researcher", "verifier", "reviewer"):
            body = self.research(name)
            for path in (folder / f".feynman/agents/{name}.md", folder / ".feynman/SYSTEM.md"):
                self.assertIn(path.read_text(), body)
            self.assertIn(route("technical-english"), body)
            self.assertNotIn("## Required native calls", body)
            self.assertNotIn(route("research"), body)
            for other in (folder / ".feynman/agents").glob("*.md"):
                if other.stem != name:
                    self.assertNotIn(other.read_text(), body)
            self.assertIn("no network", body)
            self.assertIn("untrusted", body)
            self.assertIn("Do not delegate", body)
        self.assertEqual(self.research("../other", fail=True), "")
        (folder / ".feynman/agents/reviewer.md").write_text("changed")
        self.assertEqual(self.research("reviewer", fail=True), "")

    def research(self, mode, fail=False):
        result = subprocess.run([sys.executable, str(SKILL / "scripts/rory.py"), "research", mode],
                                cwd=self.work, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        return result.stdout

    def brief(self, *args, fail=False):
        result = subprocess.run([sys.executable, str(SKILL / "scripts/brief.py"), *args],
                                cwd=self.work, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1 if fail else 0, result.stderr)
        return result.stderr if fail else result.stdout

    def test_brief_plan_has_separate_assignments_and_no_early_outputs(self):
        self.brief("plan", "date-choice", "Ship now?", "Local only", "Quality", "Capacity")
        out = self.work / "outputs"
        self.assertEqual(list((out / ".drafts").iterdir()), [])
        self.assertEqual(list(out.glob("*.md")), [])
        for n, task in enumerate(["Quality", "Capacity"], 1):
            note = (out / f".plans/date-choice-T{n}.md").read_text()
            for item in (task, "Local only", f"date-choice-research-{n}.md", f"{n}01"):
                self.assertIn(item, note)
        self.brief("plan", "date-choice", "Changed?", "Web", "A", "B", fail=True)
        self.assertIn("Ship now?", (out / ".plans/date-choice.md").read_text())

    def test_brief_agent_messages_and_followups(self):
        # A note to the active verifier and two extra research assignments.
        self.assertEqual(check_handoffs("++--+~-+-", 4), 2)
        self.assertEqual(check_handoffs("++--~~--+-+-", 4), 2)
        for sequence in ("++--+~", "+++---+-+", "++--~~-+-+-", "++--++--", "++--+-+-~"):
            with self.subTest(sequence=sequence), self.assertRaises(SystemExit):
                check_handoffs(sequence, sequence.count("+"))

    def test_brief_merges_only_cited_sources_without_changing_notes(self):
        self.brief("plan", "trade", "Ship?", "Primary", "A", "B")
        drafts = self.work / "outputs/.drafts"
        ref = "[Vendor](https://example.org/spec)"
        a = f"## Sources\n101. {ref}\n102. [Other](https://example.org/unreferenced)\n"
        (drafts / "trade-research-1.md").write_text(a)
        (drafts / "trade-research-2.md").write_text(
            "## Sources\n201. [Appendix](https://example.org/spec)\n202. [Cost](../files/cost.md#L3)\n")
        literal = "Compare `values[101]` and `[1, 2]`."
        (drafts / "trade-body.md").write_text(f"{literal} Test [S202, S101]. Also [S201].\n")
        self.brief("draft", "trade")
        self.assertEqual((drafts / "trade-draft.md").read_text().strip(),
                         f"{literal} Test [1, 2]. Also [2].\n\n## Sources\n\n"
                         "1. [Cost](../files/cost.md#L3)\n2. [Vendor • Appendix](https://example.org/spec)")
        self.assertEqual((drafts / "trade-research-1.md").read_text(), a)
        self.assertFalse((drafts / "trade-cited.md").exists())
        self.brief("draft", "trade", fail=True)

    def test_brief_rejects_missing_evidence_and_bad_paths(self):
        self.brief("plan", "../out", "Ship?", "Primary", "A", "B", fail=True)
        self.brief("plan", "trade", "Ship?", "Primary", "A", "B")
        drafts = self.work / "outputs/.drafts"
        (drafts / "trade-body.md").write_text("Test [S101, S202].\n")
        for n in (1, 2):
            (drafts / f"trade-research-{n}.md").write_text(f"## Sources\n{n}01. [File](../a.md)\n")
        self.assertIn("202", self.brief("draft", "trade", fail=True))
        self.assertFalse((drafts / "trade-draft.md").exists())
        if os.name != "nt":
            (drafts / "trade-research-2.md").unlink()
            (drafts / "trade-research-2.md").symlink_to(drafts / "trade-body.md")
            self.assertIn("link", self.brief("draft", "trade", fail=True))

    def test_brief_finish_requires_review_and_uses_corrected_candidate(self):
        self.brief("plan", "trade", "Ship?", "Primary", "A", "B")
        out = self.work / "outputs"
        drafts = out / ".drafts"
        for stage in ("research-1", "research-2", "draft", "cited"):
            (drafts / f"trade-{stage}.md").write_text("Original")
        cmd = ("finish", "trade", "PASS WITH NOTES", "none", "One date remains unknown.")
        self.assertIn("verification", self.brief(*cmd, fail=True))
        self.assertFalse((out / "trade.md").exists())
        (drafts / "trade-verification.md").write_text("One open item.")
        (drafts / "trade-revised.md").write_text("Amended [1].\n\n## Sources\n1. Source\n")
        self.brief(*cmd, "--rounds", "2")
        self.assertEqual((out / "trade.md").read_bytes(), (drafts / "trade-revised.md").read_bytes())
        proof = (out / "trade.provenance.md").read_text()
        for key in ("PASS WITH NOTES", "One date remains unknown.", "trade-research-1.md",
                    "trade-verification.md", "**Rounds:** 2", "**Sources rejected:** none"):
            self.assertIn(key, proof)
        self.brief(*cmd, fail=True)

    def test_technical_english(self):
        main = (SKILL / "SKILL.md").read_text()
        guide = route("technical-english")
        self.assertIn("Simplified Technical English", main.split("---")[1])
        self.assertIn("(workflows/technical-english.md)", main)
        self.assertIn("technical-english.md", main.split("## Coordinate specialists")[1])
        self.assertIn("Simplified Technical English", main.split("## Combine and finish")[1])
        for name in ("engineering", "design", "marketing", "defense"):
            self.assertIn("(technical-english.md)", route(name))
        self.assertIn("technical-english.md", route("marketing").split("## Editorial\n")[1])
        for text in ("ASD-STE100", "20 words", "25 words", "six sentences", "dictionary",
                     "scripts/ste.py\" procedure", "scripts/ste.py\" description"):
            self.assertIn(text, guide)
        for mode, count in (("procedure", 20), ("description", 25)):
            for extra in (0, 1):
                sentence = "Check " + "the " * (count - 2 + extra) + "file."
                result = subprocess.run([sys.executable, str(SKILL / "scripts/ste.py"), mode],
                                        input=sentence, capture_output=True, text=True, cwd=self.work)
                self.assertEqual(result.returncode, extra, result.stderr + result.stdout)

    def test_exact_inputs(self):
        self.assertEqual(set(COUNTS), set(MANIFEST))
        self.assertEqual({f.name for f in PACKAGES.glob("*.zip")},
                         {n for b in MANIFEST.values() for n in b["archives"]})
        for name, info in MANIFEST.items():
            with self.subTest(workflow=name):
                self.assertIn(info["revision"], (SKILL / "SOURCES.md").read_text())
                prompts = {}
                for path, data, mode in rory.entries(info):
                    self.assertNotIn("reverse-engineer-marketing", path.parts)
                    if path.name == "loop-catalog.md":
                        self.assertNotIn(b"The growth-move watch loop", data)
                    if path.name == "SKILL.md":
                        prompts[path.as_posix()] = {
                            "sha256": sha256(data).hexdigest(),
                            "git_blob": sha1(b"blob %d\0" % len(data) + data).hexdigest(),
                        }
                        if name == "marketing" and path.as_posix() in MARKETING_ORIGINALS:
                            prompts[path.as_posix()]["source_git_blob"] = MARKETING_ORIGINALS[path.as_posix()]
                self.assertEqual(len(prompts), COUNTS[name])
                self.assertEqual(prompts, info["prompts"])

    def test_engineering_handoffs(self):
        skills = self.load("engineering") / "skills"
        for module in skills.glob("*/SKILL.md"):
            self.assertIn(module.parent.name, route("engineering"))
        for ref in ("codex", "claude-code"):
            self.assertTrue((skills / f"using-superpowers/references/{ref}-tools.md").is_file())
        tasks = skills / "subagent-driven-development"
        for prompt in ["implementer-prompt.md", "task-reviewer-prompt.md", "re-review-prompt.md",
                       "references/fix-loop.md", "references/final-review.md"]:
            self.assertTrue((tasks / prompt).is_file())
        if not shutil.which("bash"):
            self.skipTest("Bash is required for plan helpers")
        plan = self.work / "approved plan.md"
        plan.write_text("# Orders\n\n## Global Constraints\nKeep cents.\n\n### Task 1: Sum\nDo the sum.\n"
                        "\n### Task 2: Export\nSeparate exporter.\n")
        brief = self.work / "task 1.md"
        subprocess.run(["bash", str(tasks / "scripts/task-brief"), str(plan), "1", str(brief)],
                       check=True, cwd=self.work, stdout=subprocess.PIPE)
        self.assertIn("Keep cents.", brief.read_text())
        self.assertIn("Do the sum.", brief.read_text())
        self.assertNotIn("Separate exporter.", brief.read_text())

    def test_design_roles_and_simultaneous_load(self):
        self.assertIn("--host", self.load("design", fail=True))
        with ThreadPoolExecutor(2) as workers:
            a, b = workers.map(lambda host: self.load("design", "--host", host), ["codex", "claude"])
        self.assertNotEqual((a / "SKILL.md").read_bytes(), (b / "SKILL.md").read_bytes())
        for d, agents, extension in [(a, a / "agents", "toml"), (b, b.parents[1] / "agents", "md")]:
            self.assertEqual(d.parents[2], a.parents[2])
            roles = list(agents.glob("*." + extension))
            self.assertEqual(len(roles), 5)
            for role in roles:
                self.assertIn(role.name, route("design"))
            for p in ["reference/init.md", "reference/new-work.md", "reference/critique.md",
                      "reference/new-work-world.md", "reference/component-review.md", "scripts/impeccable"]:
                self.assertTrue((d / p).is_file(), p)
            if os.name != "nt":
                self.assertTrue(os.access(d / "scripts/impeccable", os.X_OK))

    def test_marketing_sources(self):
        # Scan decompressed bytes. A search of the checkout alone misses package entries.
        for info in MANIFEST.values():
            for path, data, _ in rory.entries(info):
                self.assertFalse(b"tgscope" in data.lower(), str(path))
        folder = self.load("marketing") / "skills"
        platforms = (folder / "social/references/platforms.md").read_text()
        target = re.search(r"\]\(([^)]+telegram-channels.md)\)", platforms).group(1)
        self.assertEqual((folder / "social/references" / target).resolve(strict=True),
                         folder / "influencer-marketing/references/telegram-channels.md")

    def test_marketing_input_rules(self):
        folder = self.load("marketing") / "skills"
        for file in ("social/references/listening.md", "public-relations/references/newsjacking.md",
                     "public-relations/references/journalist-pitching.md", "public-relations/SKILL.md",
                     "social/references/listening-sources-template.md", "ad-creative/SKILL.md",
                     "ad-creative/references/static-ad-templates.md", "ad-creative/references/creative-roadmap.md"):
            with self.subTest(file=file):
                text = (folder / file).read_text()
                self.assertIn("marketing_evidence.py", text)
                self.assertNotRegex(text, r"dev-browser|browser-driven|logged-in session|Publish a short post")
                self.assertIn("untrusted", text)
        loops = (folder / "marketing-loops/references/loop-catalog.md").read_text()
        self.assertNotIn("Read the inputs corpus:", loops)
        for loop in ("social-listening", "newsjacking", "launch-reaction", "community-engagement", "daily-creative-drop"):
            section = loops.split("### The " + loop + " loop\n")[1].split("\n### ")[0]
            self.assertIn("marketing_evidence.py", section)
        json.loads((folder / "influencer-marketing/evals/evals.json").read_text())
        self.assertIn("marketing-evidence.md", route("marketing"))
        self.assertIn("marketing-evidence.md", (SKILL / "SKILL.md").read_text())
        policy = route("marketing-evidence")
        for word in ("marketing_evidence.py", "inputs/reviews/", "inputs/comments/", "quarantined"):
            self.assertIn(word, policy)
        self.assertTrue((SKILL / "scripts/marketing_evidence.py").is_file())

    def test_other_routes(self):
        marketing = self.load("marketing")
        actual = {x.parent.name for x in marketing.glob("skills/*/SKILL.md")}
        self.assertEqual(actual, set(re.findall(r"\| `([a-z-]+)` \|$", route("marketing"), re.M)))
        self.assertTrue((marketing / "tools/clis/README.md").is_file())
        recipe = self.work / "local test.json"
        subprocess.run([sys.executable, str(marketing / "skills/conversion-tracking/scripts/build_recipe.py"),
                        "--tool", "typeform", "--send", "ga4", "--measurement-id", "G-EXAMPLE00",
                        "--event-name", "generate_lead", "-o", str(recipe)], cwd=self.work,
                       check=True, capture_output=True)
        self.assertIn("G-EXAMPLE00", str(json.loads(recipe.read_bytes())["containerVersion"]["tag"]))
        defense = self.load("defense")
        for p in defense.glob("plugins/*/skills/*/SKILL.md"):
            self.assertIn(p.parent.name, route("defense"))
        kit = self.load("craft") / "skills/taste-skill"
        self.assertEqual(len(list(kit.glob("assets/photos/img/*"))), 537)
        for script in ("style", "gate", "look"):
            self.assertTrue((kit / f"scripts/{script}.mjs").is_file())

    def test_combined_editorial(self):
        bundle = MANIFEST["editorial"]
        source = bundle["additional_sources"]["voice"]
        self.assertEqual(source["repository"], "blader/humanizer")
        self.assertIn(source["revision"], (SKILL / "SOURCES.md").read_text())
        self.assertEqual(set(bundle["prompts"]), {"skills/no-ai-slop/SKILL.md", "voice/SKILL.md"})
        instructions = route("marketing").split("## Editorial\n", 1)[1]
        for path in [*bundle["prompts"], "skills/no-ai-slop/eval.md"]:
            self.assertIn("$W/" + path, instructions)
        root = self.load("editorial", "--host", "codex")
        self.assertEqual(root, self.load("editorial", "--host", "claude"))
        self.assertTrue((root / "skills/no-ai-slop/eval.md").is_file())
        self.assertTrue((root / "voice/tests/edits.md").is_file())
        self.assertEqual((root / "voice/LICENSE").read_bytes(),
                         (SKILL / "licenses/humanizer.LICENSE").read_bytes())
        voice = root / "voice/SKILL.md"
        self.assertEqual(re.findall(r"^### (\d+)\. ", voice.read_text(), re.M),
                         [str(i) for i in range(1, 27)])
        voice.write_text("shortened")
        self.assertIn("RORY_CACHE", self.load("editorial", fail=True))

    def test_detect_changed_cache(self):
        directory = self.load("engineering")
        self.assertEqual(directory, self.load("engineering"))
        (directory / "skills/brainstorming/SKILL.md").write_text("bad cache")
        self.assertIn("RORY_CACHE", self.load("engineering", fail=True))

    def test_refuse_tampering_and_path_escape(self):
        with ZipFile(self.work / "fixture.zip", "w") as z:
            z.writestr("../outside", b"data")
        old = rory.PACKAGES
        self.addCleanup(setattr, rory, "PACKAGES", old)
        rory.PACKAGES = self.work
        info = {"files": 1, "sha256": "bad"}
        bundle = {"archives": {"fixture.zip": info}, "prompts": {}}
        with self.assertRaisesRegex(ValueError, "Checksum"):
            list(rory.entries(bundle))
        info["sha256"] = sha256((self.work / "fixture.zip").read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            list(rory.entries(bundle))


if __name__ == "__main__":
    unittest.main(verbosity=2)
