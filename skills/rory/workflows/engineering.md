# Engineering

Announce the purpose in Rory's voice, for example “Using Engineering to trace the failing checkout test.” Apply that translation to every announcement, worker name, handoff and generated plan. Keep exact technical identifiers in commands and evidence.

## Load the working instructions

From the user's project, with `R` set to the absolute directory containing Rory's SKILL.md, run

```bash
E=$(python3 "$R/scripts/rory.py" prepare engineering) || exit 1
S="$E/skills"
SDD="$S/subagent-driven-development"
INLINE="$S/executing-plans"
printf '%s\n' "$E" "$S" "$SDD" "$INLINE"
```

Keep the returned absolute paths across tool calls. For each module below, **open and follow the entire `$S/<module>/SKILL.md` before starting its work**. Read in consecutive chunks if output is truncated. Treat any internal Skill invocation or prefixed skill name as this same local load operation. Resolve prompts, references and scripts relative to the file naming them. Use the complete templates with their placeholders filled. Never substitute this routing page for a prompt, call a separately installed skill, or register global startup hooks.

The coordinator loads `using-superpowers` first, including its host reference, on Engineering entry and after context recovery. This supplies the session-start instructions only while Rory is active. A worker assigned a specific job skips that bootstrap and reads its assigned prompt and dependencies. Pass absolute paths, role, worktree, inputs, constraints, expected output and the Rory naming rule into each fresh context.

- **Codex** reads `$S/using-superpowers/references/codex-tools.md`. Use the available multi-agent interface. For isolated workers use `spawn_agent` with `fork_turns: "none"` where supported. Record IDs, use `followup_task` for repairs on V2 and follow the waiting and lifecycle rules for the available version.
- **Claude Code** reads `$S/using-superpowers/references/claude-code-tools.md`. Use `Agent` and the host's task tracking and resume tools. Coordinate directly by default. When the user requests the lower-cost whole-plan handoff and nesting is available, give one orchestrator the full execution instructions and relay both decision lists verbatim.

Use the actual host tool and model permissions for each role. If fresh agents are unavailable, explain the limitation and use the applicable fallback below. Never report an independent review that didn't happen.

Check dependencies at the point of use. The plan helpers use Bash and Git. The visual companion uses Node.js. The optional `$S/writing-skills/render-graphs.js` also needs Graphviz's `dot`. The isolation helper `$S/systematic-debugging/find-polluter.sh` assumes an npm test runner.

## Choose the entry point

| Request or event | Modules to load and handoff |
| --- | --- |
| New feature, design decision, behavior change or proposal | `brainstorming` before plan mode or implementation. Follow the discovery and approval sequence below. |
| Failure, regression, flaky test or unexpected behavior | `systematic-debugging` first. Follow all phases and the repeated-failure stop. Load the tracing, defense, timing or test isolation tools it calls for. |
| Independent investigations | `dispatching-parallel-agents` for disjoint problems, then reconcile results and test together. Keep planned implementation tasks sequential. |
| Feature or fix implementation | `test-driven-development` in the implementing context. Preserve the failing-test proof, passing run and refactor checks. |
| Review request or feedback | `requesting-code-review` with its full `code-reviewer.md` for an independent review. Use `receiving-code-review` to evaluate incoming findings before editing. During plan execution use its own review cadence. |
| Create, change or test a skill | `test-driven-development` then `writing-skills` including the baseline and follow-up pressure tests with fresh agents. |
| Investigate a workflow session | `diagnosing-superpowers` with its case template, seven analyst dimensions, evidence rules and redaction process. Keep external posting subject to explicit approval. |
| Completion, fix claim, commit or PR | `verification-before-completion` for fresh evidence. Use `finishing-a-development-branch` when the work is ready for the user's integration choice. |

## Technical documents

Apply [Technical English](technical-english.md) to every design, implementation plan and technical report. Check short proposals before you show them in chat. Check each document again after corrections. Preserve the plan headings, task identifiers, test commands, exact outputs and required response fields. Give each worker the guide separately. The task helper can remove the worker instructions from the plan header.

## Discovery and approval

1. Follow the opening decision in `brainstorming`, including its quick tasks, whole-change preview, opt-out and approved spike exceptions. Read existing context first. Preserve its first-message branches, one-question-at-a-time conversation, tradeoffs and approach selection. For interface work coordinate discovery with Rory's Design workflow so shared answers carry through.
2. Offer the visual companion only at the specified moment, in its own message. On acceptance read `$S/brainstorming/visual-companion.md` in full. Run its Bash scripts by absolute path with `DISABLE_TELEMETRY=1`, using the host's process lifetime instructions. Use the supported full HTML format for Rory screens and let `--open` reveal the first screen. Share the complete keyed fallback URL privately with the user once the screen is ready.
3. Follow the short or full design path. For a project dispatch a fresh builder with `$S/brainstorming/builder-check-prompt.md`, resolve the findings and bring only the user's decisions back in one round. Use its builder self-check fallback if needed. Wait for the required approval before building. Use `docs/rory/specs/` and `docs/rory/plans/` for new documents unless the project or user specifies otherwise. Preserve the filename patterns and existing document paths.
4. On design approval load `writing-plans` immediately. Keep the plan format, numbered Task headings, Global Constraints, Review Focus and all self-review checks. In the “For agentic workers” line, translate the two launchers to `/rory Engineering with fresh agents per task` and `/rory Engineering with native execution`. Use `$rory` as the command prefix on Codex. Link the plan. Preserve the execution recommendation and choice between fresh agents per task and native execution. If the method was supplied already, keep it. Wait for plan confirmation. Enter the chosen executor directly for an already approved plan.

## Run the approved plan

Load `subagent-driven-development` for per-task agents or `executing-plans` for native execution or a host without delegation. Follow the chosen executor's full setup, question handling and stop conditions. Load `using-git-worktrees`, honor the consent and branch rules, prefer host isolation and verify the base. Run all helpers **from the selected working tree** using quoted absolute paths, including when the plan lives in another checkout.

Run `bash "$SDD/scripts/sdd-workspace" "$PLAN"` with the absolute plan path. Use only the returned plan directory. At resume, read `$SDD/references/resuming.md` and reconcile its ledger against Git before dispatch. Check branch, plan, spec, preflight conflicts and existing rulings as instructed. Keep the ledger and todos current.

For interface tasks, put Design's approved decisions in the plan and pass the relevant Design instructions to the editor. The coordinator runs Design's specialist dispatches and rendered checks alongside Engineering's reviews. Preserve the implementer's no-subagent contract.

### Fresh agents per task

1. Read the applicable references under `$SDD/references/` including `branch-guard.md`, `preflight.md` and, when applicable, `batching.md`. Capture BASE before dispatch. Run `bash "$SDD/scripts/task-brief" "$PLAN" "$N"`. Use the file identified by the helper's `wrote` line. Dispatch one fresh implementer with `$SDD/implementer-prompt.md`, the brief and a report path. The coordinator owns all further dispatches.
2. Answer worker questions. For any status other than DONE read `handling-reports.md`. Generate the full range with `bash "$SDD/scripts/review-package" "$PLAN" "$BASE" HEAD`. Send a fresh reviewer `$SDD/task-reviewer-prompt.md`, the brief, report, diff path and exact binding constraints. Require both spec and quality verdicts. Resolve uncertainty via `cannot-verify.md`.
3. Read `fix-loop.md` before **every** repair round. Resume the implementer in rounds 1–3 where possible. Switch to a fresh implementer with the prescribed escalation in rounds 4–5. Require updated test evidence, a new package from the previous reviewed head and `$SDD/re-review-prompt.md` each time. Enforce the five-round limit, adjudication and ledger rules before advancing.
4. Read `final-review.md`. Run the plan's closing checks and dispatch a fresh whole-branch reviewer with `$S/requesting-code-review/code-reviewer.md`, the merge-base package, deferred items and rulings. Apply the single fix wave and single scoped re-review when required.

### Native execution

Use `bash "$INLINE/scripts/task-start" "$PLAN" "$N"` for the brief and BASE. Execute every test and expected-output check. Run `bash "$INLINE/scripts/task-done" "$PLAN" "$N" "$BASE" --` followed by the actual test command and arguments. Follow the native final review including a fresh branch reviewer where available, the explicit self-review fallback otherwise, and its own single test-first fix pass.

For either path, preserve **Rulings I made** and **Deferred minors** in full before any cleanup. Apply the chosen executor's cleanup conditions, verify the result and run the branch finish workflow with the correct options for this checkout. Respect existing user choices and leave unrelated work intact.
