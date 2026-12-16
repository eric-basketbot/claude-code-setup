# Worktree setup for a project

Use the [parallel sessions walkthrough](../../../docs/multi-session-worktrees.md) to create and inspect a checkout.  To make the same practice part of a project's instructions, open its `CLAUDE.md` and add the [worktree section](../CLAUDE.md.fragment) if it does not already cover parallel sessions.  Review the result and start each session from the checkout assigned to its task.

## Retire an older overlay

1. Close sessions that use the older overlay.  In the project's `.claude/settings.local.json`, find the hook commands that point to the old `scripts/claude-hooks/` directory.  Remove those exact entries and keep unrelated settings.  Check `.claude/settings.json` too if you previously merged the fragment there.
2. On macOS, check the old overlay's idle-reaper and daily-janitor LaunchAgents if you installed them.  Unload the specific jobs for this project before removing their property lists.  Leave jobs for other projects in place.
3. Review the old scripts for local changes and check that neither settings nor scheduled jobs reference them before retiring them.  Use `git worktree list` to inspect existing checkouts and leave unfinished work in place.
