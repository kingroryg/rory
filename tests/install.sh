#!/bin/sh
set -eu

root=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd -P)
scratch=$(mktemp -d "${TMPDIR:-/tmp}/rory-install.XXXXXX")
trap 'rm -rf "$scratch"' EXIT
export HOME="$scratch/test home"
repo="$scratch/test checkout"
skill="$repo/skills/rory"
install="$repo/install.sh"
codex="$HOME/.agents/skills/rory"
claude="$HOME/.claude/skills/rory"
mkdir -p "$HOME" "$skill"
cp "$root/install.sh" "$install"
cd "$HOME"

reject() {
    if "$install" "$@" >"$scratch/log" 2>&1; then
        printf 'Unexpected success for ./install.sh %s\n' "$*" >&2
        exit 1
    fi
}

absent() {
    [ ! -L "$1" ] && [ ! -e "$1" ]
}

linked() {
    [ -L "$1" ] && [ "$1/SKILL.md" -ef "$skill/SKILL.md" ]
}

"$install" --help >/dev/null
reject
touch "$skill/SKILL.md"
reject --unknown
absent "$HOME/.agents"
absent "$HOME/.claude"

"$install"
"$install" --codex --claude
linked "$codex"
linked "$claude"
absent "$skill/rory"
"$install" --uninstall --claude
absent "$claude"
linked "$codex"
"$install" --codex --uninstall
absent "$codex"

# An existing directory, file or broken link must block the whole install.
mkdir "$claude"
reject
absent "$codex"
rmdir "$claude"
touch "$claude"
reject
absent "$codex"
rm "$claude"
ln -s "$scratch/another checkout" "$claude"
reject
absent "$codex"
"$install" --codex
linked "$codex"
"$install" --uninstall
absent "$codex"
[ "$(readlink "$claude")" = "$scratch/another checkout" ]
rm "$claude"

"$install" --claude
linked "$claude"
absent "$codex"
rm "$skill/SKILL.md"
"$install" --uninstall
"$install" --uninstall
absent "$claude"
printf 'Installer tests passed\n'
