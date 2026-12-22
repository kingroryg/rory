# Design

Keep Design in the coordinating thread so it can interview the user and dispatch its own specialists. Use **Design** for the workflow and plain role names for progress, questions and reports. Translate even fixed engine notices and slash commands into Rory language, such as `/rory design doctor` on Claude Code or `$rory design doctor` on Codex. Preserve the decision, warning and timing. Keep technical identifiers internal.

Use [Technical English](technical-english.md) for technical briefs, specifications, design system documentation and review reports. Give the Documentation worker the guide. Use the same guide if you write the document yourself. Check the text before you copy it to other files. Preserve the required headings, token values, YAML, schemas and report format.

## Load the host workflow

From the user's project, with `R` set to Rory's absolute skill directory, run the matching block.

```sh
# Codex
D=$(python3 "$R/scripts/rory.py" prepare design --host codex) || exit 1
printf '%s\n' "$D"
```

```sh
# Claude Code
D=$(python3 "$R/scripts/rory.py" prepare design --host claude) || exit 1
printf '%s\n' "$D"
```

Read **all** of `$D/SKILL.md` and execute it. Read every selected playbook, split part, linked prerequisite and role prompt in full when it applies. Resolve `reference/` under `$D`. Replace every embedded launcher path and bare engine command with `"$D/scripts/impeccable"` (`.cmd` on Windows without sh). Pass the absolute paths to workers. Keep the project as cwd and quote command values as data. Run `context` once per session, adding `--target` for a named route or file. Follow the host's failure procedure if unavailable. Never install hooks or repair project configuration as a side effect.

## Preserve the decisions

- Use the Commands table for explicit and implied requests, including native variants. Follow `reference/routing.md` for an empty Design request or workflow question. Respect planning, critique and audit boundaries.
- For new work or a redesign, open `reference/new-work.md`. If PRODUCT.md is missing, complete `reference/init.md` first and resume. Keep the product interview, any `shape.md` interview and the surface's two or three mode-specific questions. Reuse confirmed facts. Ask through the host's question tool or chat and wait. A local extension inherits the existing identity.
- For a new or replacement identity load `reference/new-work-world.md`. Follow the candidate and `concept-seed` rules for direction or surface, including pinned decisions. Run the prescribed decision rounds with `serve-question` and `reference/visualize.md`. Wait for the choices and verify the six-block direction contract via `surface-brief` before implementation. Give other implementers the approved contract and constraints.
- For approved comps and comp-led builds load `reference/new-work-comp.md`. Honor every `build-phase` gate, measured regions, type, asset approval in `reference/component-review.md`, comparison and provenance checks. Every UI editor reads `reference/craft-floor.md` immediately before editing.

## Dispatch the actual roles

Use the matching registered role if available. Otherwise spawn a fresh host worker for each assignment. Give it the absolute definition path and require it to read and apply the entire Codex TOML `developer_instructions` or Claude Markdown body and role limits before acting. Honor effort, tool and turn limits where supported. Keep reviewers free of inherited history (`fork_turns="none"` where available). Send exactly the playbook's packet. Leave reviewer definitions for the reviewers themselves.

| Role | Codex under `$D/agents/` | Claude Code under `$D/../../agents/` |
| --- | --- | --- |
| Asset production | `impeccable_asset_producer.toml` | `impeccable-asset-producer.md` |
| Finish review | `impeccable_finish_reviewer.toml` | `impeccable-finish-reviewer.md` |
| Motion review | `impeccable_motion_reviewer.toml` | `impeccable-motion-reviewer.md` |
| Live edit | `impeccable_manual_edit_applier.toml` | `impeccable-manual-edit-applier.md` |
| Documentation | `impeccable_documenter.toml` | `impeccable-documenter.md` |

Fan out direction comps one worker per card, up to four concurrently. Use the asset role again for approved plates. Keep live polling and replies in the coordinator. For animation follow `reference/animate.md` through normal and reduced-motion evidence and independent review. With no worker capability, use the playbook's exact fallback including `reference/degraded/` where directed and disclose the substitution.

## Close the review loops

- **Critique** follows `reference/critique.md` including host consent rules. Spawn isolated A (design judgment with the rubric path) and B (detector and browser evidence) in parallel on web, sequentially on a shared desktop window. Keep findings separate until synthesis. Native uses A inline alone. Rory coordinating a critique in the main chat is the lead, even when it assigns the assessments. Use the delegated fallback only under the playbook’s actual limitations. Respect the report, snapshot, degradation and closing question rules. If setup requires a closing notice, put it at the end of the report before the interactive questions.
- **Build** follows step 7 of `reference/new-work.md`. Capture rendered targets, states and actions in the parent. Use active hook findings or, on hookless web builds after self-check, run `"$D/scripts/impeccable" detect --json --changed` once (explicit changed files outside Git). Skip this detector on native. Send the complete evidence packet to fresh Finish review.
- Keep the specified retries and round limits. Recapture or rebuild gets fresh full review. For fixes, batch corrections, recapture and return to the same reviewer for a verdict. Honor the DESIGN.md decision before dispatching Documentation alongside the post-correction review. Wait for both, close applicable build gates and report the actual disposition, scope and remaining issues.
