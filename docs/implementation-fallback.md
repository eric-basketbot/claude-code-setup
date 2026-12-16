# Handing off an unfinished change

If a session stops, inspect the branch, staged changes and untracked files before starting another.  A second attempt can overwrite useful work.  Give the next person a short handoff.

> The Hours menu now closes on Escape.  The keyboard test still fails because focus stays in the hidden menu.  Keep the shortcut and fix where focus lands.  No release has been approved.

For an entirely new task the optional `scripts/codex-implementation-fallback.sh` helper accepts `--repo` and either `--task` or `--task-file`.  It uses one writable CLI invocation in a clean linked worktree on a task branch.  It refuses the primary checkout.  A writable session can change files.  Inspect the prompt, permissions and costs before using it.  It checks the branch and commit afterwards and never retries on another provider.  It cannot undo changes or enforce every instruction in the prompt.

The helper is outside both install profiles.  An interrupted task should stay with its existing work until someone reviews the diff.
