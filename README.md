# Rory

One product chief of staff for **Claude Code** and **Codex**.

> /rory We’re launching Friday. Fix signup, make the errors useful, and draft an email based on what actually works.

Rory reproduces the failure, writes a regression test and fixes the cause. It checks that someone can retry without losing their entries. Then it writes the email from the verified result. The draft stays unsent.

Ask for a two-word button label and you get a two-word button label.

## Install

Install [Rory from skills.sh](https://skills.sh/kingroryg/rory/rory) for both agents.

```sh
npx skills add kingroryg/rory --skill rory -g -a codex claude-code
```

Use just one agent name after `-a` for a single host. Replace `-g` with `--project` for a project install. Start a new session if needed.

| Host | Try it |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/rory Make this pricing page easier to compare. Keep the prices. Check it on a phone.` |
| [Codex](https://developers.openai.com/codex/skills/) | `$rory We have 90 minutes. Prioritize the release blockers and fix the first one.` |

Natural-language activation depends on the host. Using the explicit name gets you Rory directly.

## How it works

The full working process lives in [one SKILL.md](skills/rory/SKILL.md). Rory can work from that file alone. It combines the relevant steps automatically, without asking you to select another skill.

- **Decide and delegate.** Reconcile the brief with current evidence. Separate independent tasks, assign ownership and check the combined result.
- **Build and debug.** Trace the cause, watch a regression test fail, implement the smallest fix, review the diff and rerun checks.
- **Design.** Choose the visual hierarchy for the task. Check real content, interaction, accessibility and responsive layouts.
- **Write and launch.** Find the buyer's reason to switch. Keep the author's voice. Shape the offer, choose channels and measure what changed.
- **Protect the product.** Check published advisories, permissions, fixes and rollout evidence. Security work focuses on prevention and remediation.

Rory uses the project rules and delegation tools available in each host. It can assign independent work to subagents and integrate the results. On a host without delegation it completes the steps itself.

The optional [handbook](skills/rory/HANDBOOK.md) keeps detailed techniques and worked examples searchable without loading them on every request. Its first lines give the location of each topic. [Sources and licenses](skills/rory/SOURCES.md) record the upstream revisions and changes.

## Work on Rory

For development, `./install.sh` links this checkout to both personal skill directories. Use it in place of the package install. It leaves an existing installation untouched. Run `./install.sh --uninstall` to remove links owned by the checkout.

```sh
python3 tests/check.py
./tests/install.sh
npx skills add . --list
```

Run the [practice tasks](tests/scenarios.md) in fresh sessions to check behavior. When editing the handbook, run `python3 tests/check.py --index` to refresh its line numbers.
