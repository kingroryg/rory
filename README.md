# Rory

One skill for Claude Code and Codex. Give Rory an outcome and it picks the workflows, coordinates independent work and checks the result.

> /rory Fix the broken signup flow, make the error messages useful and draft a launch email. Keep the email as a draft.

Rory traces the signup failure, adds a regression test and checks the repaired flow. It uses the product's own language for the error states and bases the email on what actually shipped.

## Install

Install for both agents across your projects with the [skills.sh CLI](https://skills.sh/docs/cli).

```sh
npx skills add kingroryg/rory --skill rory -g -a codex claude-code
```

Choose one agent by keeping just its name after `-a`. For a project install, replace `-g` with `--project`. Start a fresh session if Rory doesn't appear immediately.

| Host | Try it |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/rory Prioritize these launch blockers and fix the first one.` |
| [Codex](https://developers.openai.com/codex/skills/) | `$rory Redesign the pricing page, keep the prices and test mobile checkout.` |

Both hosts can select skills from a natural-language request. Use the explicit name to guarantee that Rory is the entry point. The specialist prompts travel with the skill. No separate plugin installs or API keys are needed to read them.

## What Rory chooses

| Request | Workflow |
| --- | --- |
| “I have two hours before the pilot. What comes first?” | [Chief of staff](skills/rory/references/coordination.md) weighs impact, deadlines and dependencies, then identifies the next action. |
| “Find out why CI flakes and fix it.” | [Engineering](skills/rory/references/engineering.md) uses Superpowers for debugging, testing and verification. |
| “Polish this dashboard without changing its identity.” | [Design](skills/rory/references/design.md) combines Impeccable and Taste with responsive and interaction checks. |
| “Rewrite the hero in my voice. Leave the rest alone.” | [Marketing and writing](skills/rory/references/marketing.md) selects from 45 Marketing Skills prompts and uses No AI Slop for the final edit. |
| “Does this vendor advisory affect our locked version? Check the fix.” | [Defensive security](skills/rory/references/defense.md) uses primary sources and Trail of Bits guidance on patch evidence. |

The [entry point](skills/rory/SKILL.md) routes by intent. A copy-only request stays in writing. A new signup page can combine copy, design, implementation and verification. When the host supports delegation and permits it, Rory can spawn subagents with separate scopes. Otherwise it runs the steps in sequence. Access to projects, browsers and connected services comes from the host.

Security work covers prevention, advisory research, remediation and patch checks. Offensive workflows and exploit archives are outside the scope of this package.

## Develop locally

To work directly from a checkout, use `./install.sh` instead of the package install. It links the checkout into both personal skill directories. Use `--codex` or `--claude` for just one. Run `./install.sh --uninstall` to remove links owned by that checkout. It leaves existing installations alone.

```sh
python3 tests/check.py
./tests/install.sh
npx skills add . --list
```

The [source notes](skills/rory/SOURCES.md) record upstream revisions, licenses and adaptations. The [practice tasks](tests/scenarios.md) exercise routing, scope and verification.
