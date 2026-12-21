# Engineering

Read local instructions, inspect the working tree and locate the real entry point, its callers and the closest tests. Identify the smallest observable change that would satisfy the request. Use the repository's stack and test conventions.

## Pick the next step

| Task | Apply this Superpowers prompt | Evidence to keep |
| --- | --- | --- |
| Unclear feature or architectural tradeoff | [Brainstorming](../library/superpowers/brainstorming.md) | Existing constraints, alternatives and the decision that changes implementation |
| Multi-part build or requested plan | [Writing plans](../library/superpowers/writing-plans.md) | Ordered, testable changes with file boundaries. Keep the plan internal unless requested or required. |
| Failure, regression, flaky test | [Systematic debugging](../library/superpowers/systematic-debugging.md) | Reproduction, expected vs observed behavior, root cause and a test that distinguishes it |
| New or changed behavior | [Test-driven development](../library/superpowers/test-driven-development.md) and [test quality](../library/superpowers/writing-good-tests.md) | An expected failure, the smallest passing implementation and a clean rerun |
| Review a diff | [Code reviewer](../library/superpowers/code-reviewer.md) | Findings ordered by impact, with locations, consequences and evidence. Keep review-only work read-only. |
| Respond to review | [Receiving review](../library/superpowers/receiving-code-review.md) | Confirm each concern against current code and test the resulting behavior |

For a routine fix, start with the failing case. Trace the wrong value [back to its origin](../library/superpowers/root-cause-tracing.md). For timing issues, prefer [observable conditions](../library/superpowers/condition-based-waiting.md). For an established input contract, use [layered validation](../library/superpowers/defense-in-depth.md) where each layer has a distinct responsibility.

Keep changes focused. Never discard existing work to manufacture a failing baseline. For a purely visual edit, use rendered before/after checks. For a review, include relevant uncommitted changes when they are the subject. Distinguish pre-existing behavior from changes introduced by the diff. If there are no supported findings, say so and identify any meaningful coverage gaps.

## Before delivery

Apply [verification before completion](../library/superpowers/verification-before-completion.md). Rerun the relevant test, then the broader checks justified by the change. Inspect the final diff for unintended changes. For UI, verify the real interaction. For a known security fix, also use [defense](defense.md). Report the exact checks and failures. If something could not run, give the concrete reason and what remains unverified.
