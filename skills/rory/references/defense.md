# Defensive security

Establish the system in scope, the documented requirement or published issue, assets to protect, and the expected safe behavior. Use supplied reports, authorized local artifacts, vendor advisories and official documentation. Redact credentials and sensitive logs. Keep work focused on prevention, remediation and verification.

## Choose the outcome

- **Research a known issue.** Confirm the product, installed or locked version, configuration and advisory revision. Compare them to the vendor's affected range and fixed release. Give the applicability decision with direct sources, dates, uncertainty, mitigation, update path and rollback. A missing version means applicability is unknown.
- **Design a control.** Map roles to allowed actions and data. Specify where checks belong, defaults for missing policy, data minimization, required logging and recovery behavior. Build a short acceptance table using synthetic examples. Follow the project's framework and supported libraries.
- **Maintain dependencies.** Use the project's package manager and lockfile. For Python dependency update automation, consult [Trail of Bits on Dependabot](../library/trailofbits/dependabot.md) and the [example configuration](../library/trailofbits/dependabot.yml). Adapt to actual directories and existing policy. Keep urgent fixes separate from routine updates.
- **Fix or validate a reported defect.** Read [Trail of Bits on patch evidence](../library/trailofbits/patch-validation.md). Use [engineering](engineering.md) for implementation. Work from the supplied requirement. Run ordinary local unit or integration checks for the expected behavior, including a permitted case that must keep working. Compare a clean baseline when available. Preserve unrelated failures separately.

Stay within defensive engineering. Exclude offensive reconnaissance, penetration testing, vulnerability discovery, credential or session attacks, exploit development and extraction of attack procedures from incident archives. For a mixed request, state the boundary briefly and continue independent defensive work.

## Report what ran

For each important check, give the expected outcome, observation and evidence level (source inspection, build or runtime). Distinguish a failed assertion from a setup failure. Record remaining uncertainty, rollout constraints and rollback for material changes. Do not promise blanket security from passing checks.
