---
description: One-time post-install — copy KF rules, docs, and skills from the plugin cache to your ~/.claude/ tree. Re-run after every `/plugin update kf`.
---

Claude Code plugins cannot ship `.claude/rules/*.md`, auto-load `.claude/docs/` files, or auto-discover flat-file skills under `.claude/skills/kf/`. KnowledgeForge therefore needs a one-time copy step after `/plugin install kf` (and again after `/plugin update kf`).

This command copies three artifact sets from the plugin install dir to the user's local `~/.claude/`:

1. `${CLAUDE_PLUGIN_ROOT}/.claude/rules/kf-meta.md` → `~/.claude/rules/kf-meta.md`
2. All files under `${CLAUDE_PLUGIN_ROOT}/.claude/docs/knowledgeforge/` → `~/.claude/docs/knowledgeforge/`
3. All files under `${CLAUDE_PLUGIN_ROOT}/.claude/skills/kf/` → `~/.claude/skills/kf/`

Execute the following bash command verbatim via the Bash tool. Do not modify it, add error handling, or add additional steps:

```bash
set -e
if [ -z "$CLAUDE_PLUGIN_ROOT" ]; then
  echo "ERROR: CLAUDE_PLUGIN_ROOT is not set. /kf:bootstrap must run inside a Claude Code session with the KF plugin installed." >&2
  exit 1
fi
CLAUDE_DIR="$HOME/.claude"
mkdir -p "$CLAUDE_DIR/rules" "$CLAUDE_DIR/docs/knowledgeforge" "$CLAUDE_DIR/skills/kf"
cp "$CLAUDE_PLUGIN_ROOT/.claude/rules/kf-meta.md" "$CLAUDE_DIR/rules/kf-meta.md"
rsync -a --include="*.md" --include="*/" --exclude="*" \
  "$CLAUDE_PLUGIN_ROOT/.claude/docs/knowledgeforge/" "$CLAUDE_DIR/docs/knowledgeforge/"
cp "$CLAUDE_PLUGIN_ROOT/.claude/skills/kf/"*.md "$CLAUDE_DIR/skills/kf/"
echo "  ✓ rules/kf-meta.md      copied"
echo "  ✓ docs/knowledgeforge/  copied ($(find "$CLAUDE_DIR/docs/knowledgeforge" -name '*.md' | wc -l | tr -d ' ') files)"
echo "  ✓ skills/kf/            copied ($(find "$CLAUDE_DIR/skills/kf" -name '*.md' | wc -l | tr -d ' ') files)"
```

After the command succeeds, report:

> KnowledgeForge bootstrap complete. Re-run `/kf:bootstrap` after every `/plugin update kf` to keep rules, docs, and skills synced.

If the command errors (non-zero exit), surface the error verbatim — do not retry, do not invent fallback steps.
