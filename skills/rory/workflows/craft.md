# Visual craft

Use “Visual craft” in progress updates. Keep filesystem names and tool output internal. On Codex and Claude Code, run from the target project, with `R` set to the absolute Rory skill directory.

```sh
C=$(python3 "$R/scripts/rory.py" prepare craft) || exit 1
CRAFT="$C/skills/taste-skill"
printf '%s\n' "$C" "$CRAFT"
```

Use the resolved absolute paths in subsequent calls. Read each selected file **in full**, including its linked instructions as they apply. Resolve `<skill>` to `$CRAFT`, links relative to the file, and tool outputs relative to the project. Never edit the prepared bundle.

Apply [Technical English](technical-english.md) to build instructions, technical briefs and inspection reports. Preserve the approved interface copy and exact tool output.

## Select the work

- For interface wording alone read `$C/skills/taste-copywriting/SKILL.md`. Also load it when a design includes writing. Preserve approved copy and verify every claim.
- For design, critique or implementation read `$CRAFT/SKILL.md` and `$CRAFT/references/writing.md`. For a critique inspect the actual work, lead with the biggest issue and stay read-only.
- Read `$CRAFT/subskills/<id>/SKILL.md` for each direction selected by a tool or required by the brief. Direct requests can enter here too. Use `image-direction` for photo sequences, `brand-mark` for identity, `data-picture` for charts, `illustrate` for drawn scenes and `mascot` for a recurring guide. For standalone materials use `$CRAFT/references/tools.md` and the matching tool in `$CRAFT/tools/`.

## Direct and build

1. Reuse answers from Rory's design intake. Identify the audience, primary action, real evidence, identity and constraints. Ask the next unanswered question that changes the design, then wait for the answer. Preserve any approval steps already in progress.
2. For an armed 2.5 kit build (`.taste-skill/build.json` or open rounds in `.taste-skill/gate.json`) or an explicit kit request, branch to **Kit** below. Otherwise follow the current workflow. For a new layout study three peers where available, inspect supplied assets with `look.mjs --assets` and run `node "$CRAFT/scripts/style.mjs" "$kind" "$facts"` with the brief's media options. Pass only public English or German facts without names or shell syntax. Use Node 22+ and Chrome, Edge or Chromium. If Node is unavailable, follow the two-size sketch fallback.
3. Keep about five viable IDs. Repeat once with the same inputs plus `--from "$ids" --start --type`, adding `--story` for full pages and fitting actual text and media as directed. Open the named guide before building. Keep the first viable draw and its generated files, including font licenses. Record any conflict that forces a change. Apply the full-page section rule only to the surfaces it covers.
4. For substantial builds, use Rory's design reviewer or spawn an independent reviewer. Supply the brief, the full guide paths, screenshots and primary task. Give one implementer ownership of shared files. Keep all selection, rendering and gate commands with one owner. If delegation is unavailable, perform the same review separately.

## Inspect and repeat

Run `node "$CRAFT/scripts/look.mjs" "$page" --kind "$kind"` on trusted local HTML or loopback, adding `--full` for complete sites. Open the images and report in `.taste-skill/look/`. Check grouping at quarter scale, then type, crop, words and interaction at actual size. For trusted offline flows use `--task steps.json --motion task` where possible. Test the main action and keyboard return without submissions, external navigation or downloads. Have the reviewer identify the weakest view against a peer. Fix it, rerun the affected checks and inspect fresh evidence. Report actual results and remaining gaps.

## Kit

Read `$CRAFT/references/kit.md` and `$CRAFT/references/gate.md` fully. Resume existing state. Arm a new kit before writing the page. Follow the brief, copy, idea, plan, build, inspection and reporting steps in order, including all named subskills. Run the kit checks in the foreground one at a time with a ten-minute timeout. Explicitly run `node "$CRAFT/scripts/gate.mjs" "$page"` before delivery on both hosts. Reading a private prompt does not register its Claude Stop hook. Never start a duplicate gate or reset the round count. Keep the three-round limit, the two or more close looks, the required polish log and waiver rules. Report the actual `GATE:` status, open issues, changes and outstanding client material.
