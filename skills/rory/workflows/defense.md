# Defense

Use Defense for published advisories, existing reports, approved controls, dependency maintenance and verification of documented fixes. Keep the work defensive. Do not initiate attack simulation, target enumeration, exploit development or discovery campaigns. Use supported libraries for security-sensitive implementation.

Use [Technical English](technical-english.md) for all plans, technical findings, reports and recovery procedures. Keep the severity, uncertainty, control requirements and exact evidence intact.

## Load the full procedure

Run `python3 "$R/scripts/rory.py" prepare defense`. Use its printed directory as `$F`. For each applicable key open `$F/plugins/<key>/skills/<key>/SKILL.md` in full and execute its workflow. Read the complete references, resources and templates selected by the prompt. Keep the identifiers internal.

| Task | Directory key |
| --- | --- |
| Score an existing finding from supplied facts and explain unresolved metrics | `cvss-scoring` |
| Configure a project development container and local tooling | `devcontainer-setup` |
| Set up or migrate Python tooling, dependency checks, linting and tests | `modern-python` |
| Modernize C++ ownership, type safety and compiler hardening | `modern-cpp` |

Use the project's host and toolchain. Read the included shim and configuration templates before any requested setup. Do not install global hooks or redirect the user's system tools. Separate the source's local development defaults from production decisions. Pair code changes with Engineering. For consequential fixes ask an independent reviewer to compare the documented requirement with the tests, before/after evidence and release conditions. Return discrepancies for correction and rerun the affected checks.

## Protect the product

Start with the authorized system, documented requirement, assets, actors, boundaries and expected safe behavior. Use synthetic fixtures. Keep personal data and credentials out of examples, diagnostics and handoffs. Focus on defensive design, published issues, remediation and verification.

- For an advisory, compare the installed or locked version and applicable configuration with dated primary guidance. Check transitive dependencies and vendor backports. Distinguish affected, unaffected and unknown. Identify a supported fix, mitigation, compatibility checks and rollback. Keep urgent remediation separate from routine dependency updates.
- For a control, write a small role × action × resource table. Cover permitted use, denied use, missing policy and recovery. Make the trusted layer enforce the decision. Limit retained data and log outcomes without sensitive values. Use supported frameworks and established libraries.
- For a reported issue, derive a regression assertion from the documented requirement independently of the patch. Check the original behavior when available. Confirm the intended assertion ran. Compare the fix and a known-good control in the same environment. If the broader suite fails, check the same case on baseline. Preserve both observations if attribution is unclear.
- State whether the evidence comes from reading source, building or executing the behavior. Report failures and gaps independently. Keep any earlier failing results. State residual risk and the next check that would resolve it.

For a proposed release, record what can be enabled, the hold condition, who can resolve it and how to reverse the change. Communicate a known impact in plain language. Do not convert unresolved evidence into a clean bill of health.
