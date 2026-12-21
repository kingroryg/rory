# Prompt sources

Rory loads selected Markdown prompts and reference material from these pinned revisions. The links below point to the source for each collection. Each collection retains its own license. The names identify the original work and its authors.

| Local collection | Source and revision | License |
| --- | --- | --- |
| [Superpowers](library/superpowers/) | [Jesse Vincent and contributors · 522986d](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills) | [MIT](library/superpowers/LICENSE) |
| [Impeccable](library/impeccable/) | [Paul Bakaus and contributors · b89cc62](https://github.com/pbakaus/impeccable/tree/b89cc62a57037d740d3ce172e12340b1b0a2dac2/.agents/skills/impeccable) | [Apache 2.0](library/impeccable/LICENSE) and [notices](library/impeccable/NOTICE.md) |
| [Marketing Skills](library/marketing/) | [Corey Haines and contributors · 90606af](https://github.com/coreyhaines31/marketingskills/tree/90606af73c0848bc7d86e011a2e305c83961e0b3/skills) | [MIT](library/marketing/LICENSE) |
| [No AI Slop](library/no-ai-slop/) | [Peter Yang · 000650b](https://github.com/petergyang/no-ai-slop/tree/000650b156983f5159695b441477f4e63b25dc85/skills/no-ai-slop) | [MIT](library/no-ai-slop/LICENSE) |
| [Taste](library/taste/) | [Leonxlnx · bada7b7](https://github.com/Leonxlnx/taste-skill/tree/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb/skills/taste-skill) | [MIT](library/taste/LICENSE) |
| [Trail of Bits](library/trailofbits/) | [Trail of Bits and contributors · c8b8821](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins) | [CC BY-SA 4.0](library/trailofbits/LICENSE) |

## Adaptations

Rory removes standalone skill metadata, renames prompts, adjusts cross-references and normalizes whitespace. The library omits plugin registrations, launchers, executables, hooks and provider integrations. Instructions that use those tools have been omitted or adapted where needed. External integration guides and examples remain optional references.

- Superpowers includes selected planning, delegation, test, debugging, review and verification material. Rory adapts the workflows for existing checkouts and host permissions.
- Impeccable includes selected excerpts and adaptations for manual design review and implementation. Its iOS and Android references derive from [ehmo's platform design skills](https://github.com/ehmo/platform-design-skills/tree/38dad6e1e3c7f0c430a87903b3237f52922e0f4c) under the [MIT license](library/impeccable/platform-design-skills.LICENSE). The upstream notice also describes extension assets that are absent from Rory.
- Marketing Skills includes 45 selected prompts and their written references. Rory adjusts external integration links and replaces some script-dependent steps with manual checks. Additional attributions remain in the relevant files.
- No AI Slop includes the editing prompt and evaluation checklist. Taste includes selected design, writing and visual direction material adapted for use without its build tools.
- Trail of Bits material in `library/trailofbits/` includes edited excerpts from [post-patch-validation](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/post-patch-validation/skills/post-patch-validation) and [modern-python](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/modern-python/skills/modern-python), plus the unchanged Dependabot template. The excerpts condense the evidence model, remove runner-specific instructions and adjust template paths. These adaptations remain licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
