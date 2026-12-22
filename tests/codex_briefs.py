"""Live Codex regression test. Run `python3 tests/codex_briefs.py board` or use `web`.

Each run uses the configured model and can incur charges. Inspect the brief and
sources in the temporary directory. This test checks execution, not accuracy.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills/rory"
CASES = {
    "board": (300, "We have a board meeting about the 1 July help-center change. Prepare a decision brief on "
              "whether to migrate. Cover customer outcomes, accessibility, costs and operational readiness. "
              "Reconcile conflicts, quantify the tradeoffs and cite the evidence behind each major claim. "
              "Include what is still unknown. Use only the files in evidence/."),
    "web": (460, "Our field manuals must work offline for 30 days on iPhones and Android phones. Can we promise "
            "that with an installed web app? Prepare a decision brief for the product team. Check current storage "
            "limits, eviction, persistence requests, and background updates on both platforms. Cite primary sources "
            "and distinguish guarantees from assumptions."),
}


def check_handoffs(sequence, agent_count):
    researchers = len(sequence) - len(sequence.lstrip("+"))
    expected = "+" * researchers + "-" * researchers + "+-+-"
    # A message to a running agent does not start another assignment.
    # When all workers are idle, a follow-up needs a new completion.
    stages = ""
    resumed = 0
    for event in sequence:
        if event == "~":
            if stages.count("+") == stages.count("-"):
                resumed += 1
        elif resumed:
            if event == "+":
                break
            resumed -= 1
        else:
            stages += event
    if (resumed or researchers < 2 or agent_count < researchers + 2 or
            stages not in (expected, expected + "+-")):
        raise SystemExit(f"Unexpected agent order (+ launch, ~ interaction, - completion): {sequence}")
    return researchers


def check(events, project, case):
    # Codex reports anonymous completion events. Check the sequence and the
    # matching artifacts. A launch receipt alone does not establish completion.
    agents = set()
    sequence = ""
    loaded = False
    for line in events:
        event = json.loads(line)
        if event["type"] != "item.completed":
            continue
        item = event["item"]
        if item.get("tool") == "spawn_agent" and item.get("status") == "completed":
            agents.update(item["receiver_thread_ids"])
            sequence += "+"
        elif item["type"] == "sub_agent_activity":
            sequence += {"completed": "-", "interacted": "~"}.get(item["kind"], "")
        elif item["type"] == "web_search" and case == "board":
            raise SystemExit("The board task used web search.")
        elif item["type"] == "command_execution" and item.get("exit_code") == 0:
            loaded |= f"R = {SKILL}\n" in item.get("aggregated_output", "")
    if not loaded:
        raise SystemExit("Could not confirm use of the checkout skill.")
    researchers = check_handoffs(sequence, len(agents))

    outputs = project / "outputs"
    manifests = list(outputs.glob("*.provenance.md"))
    if len(manifests) != 1:
        raise SystemExit("Expected one provenance file.")
    slug = manifests[0].name[:-len(".provenance.md")]
    drafts = outputs / ".drafts"
    notes = list(drafts.glob(f"{slug}-research-*.md"))
    if len(notes) < researchers:
        raise SystemExit("Missing research notes.")
    files = [*manifests, *notes, outputs / f"{slug}.md", outputs / ".plans" / f"{slug}.md"]
    files.extend(outputs / ".plans" / f"{slug}-T{n}.md" for n in range(1, researchers + 1))
    files.extend(drafts / f"{slug}-{stage}.md" for stage in ("draft", "cited", "verification"))
    for path in files:
        if not path.is_file() or not path.read_bytes().strip():
            raise SystemExit(f"Missing or empty file: {path}")
    status = manifests[0].read_text().replace("*", "")
    if not re.search(r"(?im)^\s*(?:-\s*)?Verification:\s*PASS(?: WITH NOTES)?[. \t]*$", status):
        raise SystemExit("Missing or incomplete verification. Inspect provenance.")
    report = (outputs / f"{slug}.md").read_text()
    body, _, sources = report.partition("## Sources")
    if not sources or not re.search(r"\[\d+(?:,\s*\d+)*\]", body):
        raise SystemExit("Missing numbered citations or Sources section.")
    if case == "web" and len(set(re.findall(r"https?://[^\s)]+", sources))) < 2:
        raise SystemExit("Expected sources for both platforms.")
    if case == "board":
        targets = set(re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", sources))
        allowed = {f"../evidence/{p.name}" for p in (project / "evidence").glob("*.md")}
        if not targets or not targets <= allowed:
            raise SystemExit("Missing or invalid local source links.")
    print(f"{len(agents)} agents, {len(files)} files. Inspect {outputs / (slug + '.md')}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    case = parser.parse_args().case
    limit, prompt = CASES[case]
    root = Path(tempfile.mkdtemp(prefix=f"rory-{case}-")).resolve()
    project = root / "project"
    skills = project / ".agents/skills"
    skills.mkdir(parents=True)
    (skills / "rory").symlink_to(SKILL, target_is_directory=True)
    if case == "board":
        shutil.copytree(HERE / "fixtures/brief", project / "evidence")
    installed = Path.home() / ".agents/skills/rory/SKILL.md"
    answer = root / "answer.md"
    cmd = ["codex", "--search", "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write",
           "--color", "never", "-o", answer, "-c",
           f"skills.config=[{{path={json.dumps(str(installed))},enabled=false}}]", "$rory " + prompt]
    print(f"{case} · {limit}s · {root}", flush=True)
    env = dict(os.environ, RORY_CACHE=str(project / ".rory-cache"))
    with (root / "events.jsonl").open("w+") as events:
        start = time.monotonic()
        proc = subprocess.Popen(cmd, cwd=project, env=env, stdin=subprocess.DEVNULL,
                                stdout=events, start_new_session=True)
        try:
            status = proc.wait(timeout=limit)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
            raise SystemExit("Codex exceeded the deadline or was interrupted.")
        print(f"Codex took {time.monotonic() - start:.1f}s")
        if status or not answer.is_file() or not answer.read_bytes().strip():
            raise SystemExit(f"Missing final response or failed Codex run (exit {status}).")
        events.seek(0)
        check(events, project, case)


if __name__ == "__main__":
    main()
