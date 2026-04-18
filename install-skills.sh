#!/usr/bin/env bash
# install-skills.sh — symlink seo-heist skills into ~/.claude/commands/
#
# Makes /seo-heist and /blog-pipeline available in any Claude Code session.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="$SCRIPT_DIR/skills"
CLAUDE_COMMANDS_DIR="$HOME/.claude/commands"

if [ ! -d "$SKILLS_DIR" ]; then
    echo "Error: skills/ directory not found at $SKILLS_DIR" >&2
    exit 1
fi

mkdir -p "$CLAUDE_COMMANDS_DIR"

for skill in "$SKILLS_DIR"/*.md; do
    skill_name="$(basename "$skill")"
    target="$CLAUDE_COMMANDS_DIR/$skill_name"

    if [ -L "$target" ]; then
        # Existing symlink — refresh it
        rm "$target"
    elif [ -e "$target" ]; then
        echo "Warning: $target already exists and is not a symlink. Skipping."
        continue
    fi

    ln -s "$skill" "$target"
    echo "Installed: /${skill_name%.md}  →  $skill"
done

echo ""
echo "Done. Restart Claude Code (or run /help) to see the new slash commands."
