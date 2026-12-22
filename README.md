# Rory

One chief of staff for Claude Code and Codex. Ask for the outcome once. Rory chooses the workflows, asks the questions they need, coordinates specialists and checks the result.

> /rory Build a pricing page for our new team plan. Help me decide the offer first, write the page and check the checkout flow on mobile.

Rory starts with the buyer, terms and evidence. It carries those answers into the design interview, shows directions for approval and plans the implementation. The build gets code review and a separate visual review. You can also ask for a single edit, a critique or a plan.

## Install

Install [Rory from skills.sh](https://skills.sh/kingroryg/rory/rory) for both hosts.

```sh
npx skills add kingroryg/rory --skill rory -g -a codex claude-code
```

Start a fresh session. One skill supplies both entry points.

| Host | Native invocation |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/rory Redesign the checkout. Ask me about the flow before building.` |
| [Codex](https://developers.openai.com/codex/skills/) | `$rory Redesign the checkout. Ask me about the flow before building.` |

Codex CLI uses the dollar prefix for skills. You can also select Rory in `/skills`. Hosts that pass plain text to the model can match “/rory” or a natural-language request. Implicit selection depends on the host.

## What runs

[The coordinator](skills/rory/SKILL.md) opens the applicable routing instructions. Those load the full workflows and their tools from this installation. Three Marketing prompts include [safety changes](skills/rory/SOURCES.md). Install the whole skill directory. You never need to invoke the internal workflows separately.

| Workflow | What it handles |
| --- | --- |
| [Research](skills/rory/workflows/research.md) | Source checks, evidence comparisons, research reports, literature reviews, PDF analysis and software benchmarks. |
| [Engineering](skills/rory/workflows/engineering.md) | Discovery one question at a time, alternatives, approvals, planning, test-first changes and debugging. The per-task path dispatches a fresh implementer and reviewer, follows fix and re-review rounds and ends with branch review. |
| [Design](skills/rory/workflows/design.md) | Product interviews, visual choices, approved comps, assets, motion and finish. Each host has its own prompt and five role definitions. Web critiques use independent design and evidence assessments when allowed. |
| [Visual craft](skills/rory/workflows/craft.md) | Typography, imagery, illustration, composition, copy, browser inspection and repeated polish. |
| [Marketing and Editorial](skills/rory/workflows/marketing.md) | Positioning, research, campaigns, conversion, measurement and writing. Includes interviews, simulated advisory panels and copy review. Editorial runs both writing prompts together, checks the draft against your voice and preserves quotes and facts. |
| [Defense](skills/rory/workflows/defense.md) | Advisory assessment, severity scoring, project hardening, controls and evidence for reported fixes. Offensive workflows and exploit archives are excluded. |

For a clean rewrite, try “Humanize this in my voice” with a draft and an optional writing sample. Ask to “show the edits” for a brief explanation, or “flag awkward passages without rewriting” for a review.

## Research

Rory selects Research from the question. You do not need a second command.

- “Compare these two reports. Why do the results differ?” Rory prepares a comparison with evidence, limitations and confidence.
- “Which studies support this claim?” Rory searches for primary sources and checks each citation.
- “Summarize this PDF.” Rory uses the specified source. It checks the relevant pages and identifies gaps.
- “Investigate the options for our search index.” Rory prepares a plan and a report. It records the sources and the checks in a separate file.

Rory chooses the amount of research from the decision and the evidence. A request for a short answer can still require several checks.

| Request | Work that Rory assigns |
| --- | --- |
| One fact | The lead checks a primary source and replies directly. |
| Small comparison | The lead prepares the matrix. A separate verifier checks it against the sources. |
| Broad comparison | A researcher handles one part while the lead handles another. A fresh verifier checks the matrix. |
| Brief with independent questions | Researchers work in parallel. The lead writes the draft. A verifier checks each claim and citation. A separate reviewer then examines the cited draft. |

Claude Code uses `Agent` or the legacy `Task` tool. Codex uses `spawn_agent`. No extra command is necessary. The host controls whether workers can run. If a required call fails, Rory reports the gap and performs the checks it can. A local-only request applies to every worker.

The loader reads the complete selected workflow in one operation. Rory keeps the evidence, citations and required review records. It uses Markdown unless you request another format. Independent checks can take longer than a direct answer.

For decision briefs, Codex gives each researcher a separate question and a range of source numbers. The lead writes the brief once. A local script numbers the citations and makes the source list. A verifier checks each claim against the original sources. A separate reviewer then examines the cited draft. After review, the script copies the final brief and records the results that the lead supplies.

Research uses the tools that the host provides. The workflow does not require a second application. Some sources require network access or an account. Rory records missing evidence. It requests the execution environment before it runs a software replication.

## Technical writing

Rory applies [Simplified Technical English](skills/rory/workflows/technical-english.md) to technical plans and documents in every workflow. This includes chat, files and documents from agents. Marketing copy keeps its intended voice.

The [ASD-STE100 standard](https://www.asd-ste100.org/STE_downloads.html) includes the writing rules and dictionary. For local access, set `RORY_STE_PDF` to the path of an official Issue 9 PDF. Rory also checks `~/.cache/rory/references/ASD-STE100_ISSUE9.pdf`.

The local script checks sentence length, paragraph length, contractions and semicolons. It cannot confirm full compliance. Check the vocabulary and meaning against the standard. Use the applicable command for each type of text.

```sh
python3 skills/rory/scripts/ste.py procedure steps.md
python3 skills/rory/scripts/ste.py description overview.md
```

Omit the file name to use standard input. Exit code 0 indicates no findings. Code 1 indicates a possible problem. Code 2 indicates an input error.

## Customer feedback and social posts

Rory uses a [local filter](skills/rory/workflows/marketing-evidence.md) for public posts, news feeds, customer reviews and campaign comments. It removes links and hidden markup. It withholds records that match common instructions or secret formats. The filter does not use the network. Detection can miss harmful text or exclude useful feedback. Treat every result as untrusted data.

Use filtered exports for LinkedIn, X and RSS. The public query examples for Reddit, Hacker News and Bluesky use Bash, curl and jq. They send the public query to the selected service. Keep private information out of queries. Rory prepares drafts for review.

## Requirements and behavior

- Python 3.9+ unpacks the selected workflow locally. The full install is about 99 MiB including a photo library. Verified files are cached under `~/.cache/rory` by default. Set `RORY_CACHE` to a private writable directory to override it.
- The host reads the prompts and invokes tools. Actual delegation depends on the host's permissions and capabilities. If a specialist definition is unregistered, Rory gives it to a fresh general-purpose worker. If a tool is unavailable, Rory follows the documented fallback and flags the gap.
- Some workflows need Bash and Git, Node.js, a browser or access to an authorized service. Visual craft uses Node 22+ and a Chromium browser for full inspection. Design's launcher can download a checksum-verified engine on first use. The install leaves global hooks and assistant configuration alone. Rory runs the applicable checks during the task.
- [Source credits and changes](skills/rory/SOURCES.md) and the [package manifest](skills/rory/packages/manifest.json) identify 104 skill files, including the two host editions of Design. Research includes 10 additional workflow prompts, four role definitions and the general research instructions. Each ZIP preserves the source trees without advertising dozens of commands to the host.

## Verify or develop

For a local checkout, `./install.sh` links both personal skill directories if free. Use `./install.sh --uninstall` to remove only those links. For an existing package install, use the skills command above to update.

```sh
python3 skills/rory/scripts/rory.py verify
python3 tests/check.py
python3 tests/marketing_evidence.py
python3 tests/ste.py
./tests/install.sh
python3 tests/hosts.py  # optional, with both CLIs installed
```

The host check uses discovery only. The [practice tasks](tests/scenarios.md) exercise behavior in fresh sessions.

### Live Codex tests

These optional tests use your configured model and can incur charges. Each test prints the path to its temporary project and event log.

```sh
python3 tests/codex_briefs.py board
python3 tests/codex_briefs.py web
```

The board test supplies six local files and allows 300 seconds. The web test requires current primary sources and allows 460 seconds. Each limit includes startup, research, verification, review and the final reply. These limits apply only to the tests.

The tests check agent events, required files and the reported verification status. Read the briefs and review notes to assess accuracy.

### Compare a package with its sources

1. Get the source revisions from the manifest.
2. Put the selected files in `<directory>/<key>-sources/` for each key. See [the builder](tools/build.py) for the paths.
3. For Editorial, include `<directory>/voice-sources/` for the second source under `additional_sources`.
4. Run `python3 tools/build.py <directory> --check` with the GitHub CLI available.

The builder verifies each input against Git before it applies the [Marketing changes](tools/marketing.py). It checks the archived content and mode. Use `--only marketing` to check the marketing package alone. For an offline check, supply cached Git tree responses in `<key>-tree.json` and add `--offline`. Omit `--check` to rebuild.
