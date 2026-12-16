# Changes

## 2.0.0

The default install includes a working agreement and two file hooks.  The optional advanced profile adds project notes, a local patch preview and independent review tools.  Capture requires a separate choice for each project.

- Review commands accept the question in the prompt.  Previewing a patch runs locally.  Sending it requires the checksum of the approved patch and the reviewer names.
- The patch runner now supports Claude Code and Codex directly.  Run other providers separately.  Output goes to the terminal.  New files must be staged to be included.
- No automatic switch to a separately billed service.  The optional native Kimi adapter defaults to paid retry off.
- Each notes folder belongs to a single project.  The two capture hooks check the resolved path.
- Manual worktree instructions replace the automated project hooks.  Follow the [migration steps](project-overlay/multi-session-worktrees/scripts/README.md) to retire an older installation.
- The release scanner accepts a private list kept outside the checkout.
- Review [upgrade notes](docs/quickstart.md) before replacing older files.  Review the [companion guide](https://github.com/eric-basketbot/claude-novel-patterns) for 18 practices and two fictional projects.

## Earlier versions

The initial pack included file checks, project notes and an optional worktree overlay.  The July 2026 update added shared instructions, provider adapters and configuration checks.  Earlier versions are preserved in Git history.
