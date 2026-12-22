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

[The coordinator](skills/rory/SKILL.md) opens the applicable routing instructions. Those load the **complete original prompts** and their tools from this installation. Install the whole skill directory. You never need to invoke the internal workflows separately.

| Workflow | What it handles |
| --- | --- |
| [Engineering](skills/rory/workflows/engineering.md) | Discovery one question at a time, alternatives, approvals, planning, test-first changes and debugging. The per-task path dispatches a fresh implementer and reviewer, follows fix and re-review rounds and ends with branch review. |
| [Design](skills/rory/workflows/design.md) | Product interviews, visual choices, approved comps, assets, motion and finish. Each host has its own prompt and five role definitions. Web critiques use independent design and evidence assessments when allowed. |
| [Visual craft](skills/rory/workflows/craft.md) | Typography, imagery, illustration, composition, copy, browser inspection and repeated polish. |
| [Marketing and Editorial](skills/rory/workflows/marketing.md) | Positioning, research, campaigns, conversion, measurement and writing. Includes interviews, simulated advisory panels and copy review. Editorial runs both writing prompts together, checks the draft against your voice and preserves quotes and facts. |
| [Defense](skills/rory/workflows/defense.md) | Advisory assessment, severity scoring, project hardening, controls and evidence for reported fixes. Offensive workflows and exploit archives are excluded. |

For a clean rewrite, try “Humanize this in my voice” with a draft and an optional writing sample. Ask to “show the edits” for a brief explanation, or “flag awkward passages without rewriting” for a review.

### Requirements and behavior

- Python 3.9+ unpacks the selected workflow locally. The full install is about 99 MiB including a photo library. Verified files are cached under `~/.cache/rory` by default. Set `RORY_CACHE` to a private writable directory to override it.
- The host reads the prompts and invokes tools. Actual delegation depends on the host's permissions and capabilities. If a specialist definition is unregistered, Rory gives it to a fresh general-purpose worker. If a tool is unavailable, Rory follows the documented fallback and flags the gap.
- Some workflows need Bash and Git, Node.js, a browser or access to an authorized service. Visual craft uses Node 22+ and a Chromium browser for full inspection. Design's launcher can download a checksum-verified engine on first use. The install leaves global hooks and assistant configuration alone. Rory runs the applicable checks during the task.
- [Source credits and changes](skills/rory/SOURCES.md) and the [package manifest](skills/rory/packages/manifest.json) identify all 92 prompt files, including the two host editions of Design. Each ZIP preserves the source trees without advertising dozens of commands to the host.

## Verify or develop

For a local checkout, `./install.sh` links both personal skill directories if free. Use `./install.sh --uninstall` to remove only those links. For an existing package install, use the skills command above to update.

```sh
python3 skills/rory/scripts/rory.py verify
python3 tests/check.py
./tests/install.sh
python3 tests/hosts.py  # optional, with both CLIs installed
```

The host check uses discovery only. The [practice tasks](tests/scenarios.md) exercise behavior in fresh sessions.

To compare packages with original source trees, place the pinned files under `<directory>/<key>-sources/` using the keys in the manifest. Editorial also needs `<directory>/voice-sources/` for the second source listed under `additional_sources`. Only the selected paths in [the builder](tools/build.py) are required. Run `python3 tools/build.py <directory> --check` with the GitHub CLI available. It fetches the Git tree metadata and compares each selected file's Git blob, archived bytes and mode. Use `--only editorial` to check just the writing bundle. Omit `--check` to rebuild. Use `--offline` with matching cached recursive Git tree responses named `<key>-tree.json`.
