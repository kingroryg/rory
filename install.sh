#!/bin/sh
set -eu

usage() {
    cat <<'EOF'
Usage: ./install.sh [--codex] [--claude] [--uninstall]

Link Rory from this checkout into both personal skill directories by default.
  --codex       Select ~/.agents/skills/rory
  --claude      Select ~/.claude/skills/rory
  --uninstall   Remove only links pointing to this checkout
  -h, --help    Show this help
EOF
}

codex=no
claude=no
uninstall=no
for option do
    case "$option" in
        --codex) codex=yes ;;
        --claude) claude=yes ;;
        --uninstall) uninstall=yes ;;
        -h|--help) usage; exit 0 ;;
        *) printf 'Unknown option %s\n' "$option" >&2; usage >&2; exit 2 ;;
    esac
done

: "${HOME:?Set HOME to your home directory}"
root=$(CDPATH= cd -P "$(dirname "$0")" && pwd -P)
skill=$root/skills/rory
set --
if [ "$codex" = yes ] || [ "$claude" = no ]; then
    set -- "$@" "$HOME/.agents/skills/rory"
fi
if [ "$claude" = yes ] || [ "$codex" = no ]; then
    set -- "$@" "$HOME/.claude/skills/rory"
fi

ours() {
    [ -L "$1" ] && [ "$(readlink "$1")" = "$skill" ]
}

if [ "$uninstall" = yes ]; then
    for target do
        if ours "$target"; then
            rm "$target"
            printf 'Removed %s\n' "$target"
        fi
    done
    exit 0
fi

if [ ! -f "$skill/SKILL.md" ]; then
    printf 'Missing %s/SKILL.md\n' "$skill" >&2
    exit 1
fi

# Check every destination before installing any links.
for target do
    if ! ours "$target" && { [ -e "$target" ] || [ -L "$target" ]; }; then
        printf 'Refusing to replace %s\n' "$target" >&2
        exit 1
    fi
done
for target do
    mkdir -p "${target%/*}"
done
for target do
    if ! ours "$target"; then
        ln -sn "$skill" "$target"
    fi
    printf 'Ready %s\n' "$target"
done
