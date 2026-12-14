# hooks/

Source-of-truth for KnowledgeForge hook scripts. These files install to `~/.claude/hooks/` — copy them there to activate.

## Files

| File | Hook Type | Purpose |
|------|-----------|---------|
| `kf-event-log.py` | Utility (imported) | Shared append-only event bus (`~/.claude/logs/kf-events.jsonl`) |
| `kf-route.py` | UserPromptSubmit | Classifies prompts via Gemini Flash Lite, injects `[KF-ROUTE]` directive |
| `kf-session-start.py` | SessionStart | Injects session resume context + project config (Gas City Pattern #4) |
| `kf-stats.py` | Standalone | Usage statistics — run directly or via `/kf-stats` command |
| `kf-stop-validator.py` | Stop | Mode-specific quality checklists; blocks stop if checklist fails |
| `kf-precompact.py` | PreCompact | Persists session state to `.kf/state/` before context compaction |
| `kf-postcompact.py` | PostCompact | Injects minimal state context after compaction |
| `kf-edit-nudge.py` | PostToolUse | Nudges Claude to checkpoint after every 10 file edits |
| `mempalace-wiki-mine.py` | PostToolUse | Auto-mines wiki/ paths after Write/Edit for MemPalace indexing |
| `kf_module_index.txt` | Data | Compact mode/decision taxonomy fed to Gemini for routing |

## Installing

Copy all `.py` and `.txt` files to `~/.claude/hooks/`:

```bash
cp hooks/*.py hooks/*.txt ~/.claude/hooks/
```

Then register hooks in `~/.claude/settings.json` under the `hooks` key. See Claude Code docs for hook registration format.
