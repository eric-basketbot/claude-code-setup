# Changes

## 2.1.0

- [Follow a saved decision](docs/notes-practice.md) back to its source.  The [sample library](memory-system/library/README.md) includes keyboard and reload checks you can adapt.
- [Review a patch](docs/check-a-review.md) that changed after the first pass.  Compare the behavior requested with what the tests prove.
- Repeating the notes audit on a fresh project no longer flags its previous report as an unindexed note.  The report no longer claims a scheduled job is installed.
- Both profiles keep their existing defaults.  No new services are required.  For an existing 2.0 Advanced installation, the first preview will normally stop at the changed audit script.  Follow the [upgrade instructions](docs/quickstart.md#coming-from-an-earlier-install) to compare and back up files before replacing them.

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
