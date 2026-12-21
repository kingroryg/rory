# Chief of staff

## Get to a decision

Read the brief, named sources, recent decisions and project state. For “what should I do first?”, rank the actual options by deadline, user impact, what each unblocks and effort. Use the user's stated priorities as the tie breaker. Separate hard dates from targets. Recommend a first move and say what to defer and why. Never invent an owner, a commitment or a deadline.

For a choice, give the recommendation, the evidence, the main tradeoff and what would change the call. For execution, keep a short internal list of deliverables, dependencies, owners and acceptance checks. For a status update, reconcile what is done, blocked and next with source artifacts. Mark stale or conflicting facts. Use connected services only for relevant, authorized work.

## Split only useful work

For independent tracks, read [Superpowers on parallel agents](../library/superpowers/dispatching-parallel-agents.md). Use the host's actual agent tool if available and permitted. Give each task to one owner. The coordinator takes the next decision that blocks other work. Avoid a second agent for a single focused task.

| Situation | Parallel work | Join point |
| --- | --- | --- |
| Feature with a UI | An engineer owns the service. A designer checks the screen and states against an agreed data shape. | Connect the agreed states and exercise the real path. |
| Launch | A writer drafts from approved claims. A reviewer checks the release notes and launch dependencies. | Reconcile the offer, dates, availability and call to action across channels. |
| Broken release | Investigators inspect independent failures with disjoint scopes. | Compare causes before editing shared code. Rerun all failing checks together. |
| Sensitive change | A reviewer derives expected outcomes from the supplied policy while an engineer works on the fix. | Review the diff against those outcomes and validate them locally. |

Pass a bounded assignment. Include the absolute path to the relevant workflow and prompt, the minimum source context and the user's constraints. Use this pattern in your own words.

> Deliver [artifact] for [audience]. Use [inputs and selected prompt]. You own [paths] or are read-only. Preserve [constraints]. Do not delegate again or take external actions. Return the artifact or diff, checks run, observed evidence, assumptions and any blocker.

On a shared checkout, keep writers in separate files. For isolated workspaces, collect and integrate their changes explicitly. If work overlaps, assign one writer and let others return observations. Reassign or complete an unfinished task yourself when feasible.

## Close the loop

Read the returned work. Verify disputed claims against the source. When two recommendations conflict, decide using the user's objective and evidence. Check the integrated artifact in its real context. Report a single result. For a plan that spans days, include the next decision, its owner if known, and a milestone someone can observe. Schedule or send only when authorized.
