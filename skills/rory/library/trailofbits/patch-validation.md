# Patch validation

> Adapted excerpts from Trail of Bits, post-patch-validation and its evidence model. Licensed under CC BY-SA 4.0. See LICENSE.

## Design basis

Validate a security patch against the reported bug and the surrounding code it affects. Give the
patch author reproducible failures to fix and identify what still needs testing. A useful result
helps the author decide what to change and helps a reviewer see what was actually exercised.

Report each supported failure and each gap independently. An unrelated timeout should not hide them.

The result's evidence level describes what ran. `source` means only source or patch invariants
were checked. `build` means target code was compiled or analyzed without executing the reported
behavior. `runtime` means the reported behavior and its safety assertions executed. This is a
declared scope that reviewers must check against the artifacts. Passing source checks does not establish runtime behavior.

## Checking the suite

Suite checks run on the patched revision first. A completed failure triggers the same check on
baseline. If baseline passes, report the failure after the patch. If both fail, preserve both logs
and report that attribution is unresolved. Do not assume matching exit codes mean the same failure.

## Handoff

Return each finding with its check ID and logs to the patch author. Identify the missing evidence
behind each gap. After a revision, pin the new patch and save a fresh result without overwriting
the earlier run. This gives authors a repair target and reviewers a record of what changed.

Human review should inspect whether the declared root-cause surface is complete. The runner can
prove that the supplied checks behaved as claimed; it cannot prove that an omitted path does not
exist.
