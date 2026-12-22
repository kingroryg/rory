# Sources and credits

The coordinator and routing instructions are Rory’s. The bundled files below remain under their respective licenses. The [manifest](packages/manifest.json) records the source revisions and paths. Each prompt has a Git blob ID and a SHA-256 digest for the packaged bytes. For three modified Marketing prompts, `source_git_blob` identifies the original file. The other 101 skill files match their pinned sources.

| Work | Revision | Terms |
| --- | --- | --- |
| Superpowers by Jesse Vincent and contributors | [522986d](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills) | [MIT](licenses/superpowers.LICENSE) |
| Impeccable by Paul Bakaus and contributors | [b89cc62](https://github.com/pbakaus/impeccable/tree/b89cc62a57037d740d3ce172e12340b1b0a2dac2/.agents/skills/impeccable) | [Apache 2.0](licenses/impeccable.LICENSE) and [notices](licenses/impeccable.NOTICE) |
| Platform Design Skills by ehmo, via Impeccable | [38dad6e](https://github.com/ehmo/platform-design-skills/tree/38dad6e1e3c7f0c430a87903b3237f52922e0f4c) | [MIT](licenses/platform-design-skills.LICENSE) |
| Taste Skill by Leonxlnx | [bada7b7](https://github.com/Leonxlnx/taste-skill/tree/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb/skills/taste-skill) | [MIT](licenses/taste.LICENSE) |
| Marketing Skills by Corey Haines and contributors | [90606af](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills) | [MIT](licenses/marketing.LICENSE) |
| No AI Slop by Peter Yang | [000650b](https://github.com/petergyang/no-ai-slop/tree/000650b156983f5159695b441477f4e63b25dc85/skills/no-ai-slop) | [MIT](licenses/no-ai-slop.LICENSE) |
| Humanizer by Siqi Chen | [772ddef](https://github.com/blader/humanizer/tree/772ddef05eaca885ea74a24eb3ff56c96a200a3b) | [MIT](licenses/humanizer.LICENSE) |
| Feynman by Companion, Inc. | [2d2eaae](https://github.com/Companion-Inc/feynman/tree/2d2eaae488dd81e34aee34b1f8b5d2611f61722b) | [MIT](licenses/feynman.LICENSE) |
| Trail of Bits and contributors | [c8b8821](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins) | [CC BY-SA 4.0](licenses/trailofbits.LICENSE) |

## Distribution details

| Package | Contents |
| --- | --- |
| Engineering | Superpowers, 15 prompts. Includes the complete skills tree, original agent prompts, scripts, hook templates, documentation and package metadata used by the workflows. |
| Design | Impeccable, two host editions. Includes both skills, their playbooks, launchers, checksums, five role definitions per host, hook templates and notices. The launcher resolves the external engine on demand. |
| Visual craft | Taste Skill, 17 prompts. The full skills tree is split between `craft.zip` and `photographs.zip` at the original paths. Keep all media, library, typeface and icon credits with their respective assets. The photo index distinguishes public-domain assets from on-demand resources. Demo assets have separate credits, including Unsplash. Check individual licenses before using media in a deliverable. |
| Marketing | Marketing Skills, 52 prompts. Includes the selected skills with their references and evals, the tools tree and partner data. The reconnaissance-based module is excluded. The growth-move watch section is removed from `skills/marketing-loops/references/loop-catalog.md`. References to the absent module in other prompts are inactive. |
| Editorial | No AI Slop and Humanizer, two unmodified prompts in one workflow. The original evaluation, both sets of metadata and assets, and the extra editing cases are included. The second source lives under `voice/` with its canonical root prompt. Its identical CLI mirror is omitted. The adapter reconciles output formats and preserves supplied facts in style edits. |
| Research | Feynman, 12 skill files, 10 complete workflow prompts, four role definitions and the research instructions. Rory resolves slash commands to their prompt files. It uses the host’s search and delegation tools. The separate application, account setup, session tools and infrastructure utilities are outside the bundle. |
| Defense | Trail of Bits, four complete modules for CVSS scoring, development containers, modern Python and C++. Two Python shim symlinks are stored as ordinary copies of their sibling scripts. The control and remediation guidance in [Defense](workflows/defense.md) adapts the [post-patch validation](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/post-patch-validation) evidence model and adds role and release checks. Those adaptations remain under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). |

Rory changes how the host invokes these workflows and presents their names. The adapters map calls to bundled files, apply host permissions, supply manual checks when hooks are inactive, and coordinate approvals and independent reviews. There is no global plugin or hook installation. This distribution excludes exploit datasets and offensive security tooling.

## Marketing changes

The build removes a flagged analytics vendor, its links and its benchmarks from the Telegram guidance. The influencer prompt and its test use channel data and explicit assumptions. The platform guide links to the local checklist.

The ad creative and public relations prompts require the [Marketing evidence](workflows/marketing-evidence.md) procedure. It applies to ad templates, the creative roadmap, social listening, the source template, reactive press work and journalist research. Five recurring tasks use the same controls. The filter processes third-party text before analysis. The procedures use filtered exports in place of signed-in browser sessions.

## Technical writing reference

Rory uses [ASD-STE100 Simplified Technical English, Issue 9](https://www.asd-ste100.org/STE_downloads.html) for technical plans and documentation. The [guide](workflows/technical-english.md) and [local checks](scripts/ste.py) are original. The standard and its dictionary belong to ASD. The package does not include either document.
