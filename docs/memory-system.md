# Keep project notes separate

Start with a small index.  Put decisions under `project/index.md` and repeatable checks under `testing/index.md`.  Link to longer notes.  Keep personal preferences in your own configuration.

Try [the conflicting notes exercise](notes-practice.md) before relying on a saved decision.  For checks that travel between projects, use the [sample library](../memory-system/library/README.md).  You can write notes by hand with capture off.

## Initialize one project

In macOS Terminal or a Linux shell, run from this pack's checkout.  This example creates two empty practice directories and separate local notes.

```sh
practice="$(mktemp -d)"
mkdir "$practice/sandbox" "$practice/library" "$practice/drawing"
HOME="$practice/sandbox" ./install.sh --advanced --bootstrap-project "$practice/library"
HOME="$practice/sandbox" ./install.sh --advanced --bootstrap-project "$practice/drawing"
HOME="$practice/sandbox" AI_MEMORY_PROJECT_ROOT="$practice/library" \
  python3 -B "$practice/sandbox/.claude/hooks/memory_health_audit.py"
HOME="$practice/sandbox" AI_MEMORY_PROJECT_ROOT="$practice/drawing" \
  python3 -B "$practice/sandbox/.claude/hooks/memory_health_audit.py"
```

Each audit prints a different report path under the disposable home.  The pack stores its notes under `~/.claude/projects` and records the resolved project path.  If two projects map to one directory name, the second gets a separate `setup-notes-*` folder.  The pack refuses to take over an existing nonempty notes folder it does not own.  If your editor expects its default folder name, choose project paths that produce different names and verify which index your editor loads.

## Optional capture

Capture starts off in both profiles.  To enable it in your own account, set `project` to the absolute path of a project whose conversation you want to keep.  From the pack checkout in macOS Terminal or a Linux shell, run the following.

```sh
./install.sh --advanced --bootstrap-project "$project" --capture
(cd "$project" && AI_MEMORY_PROJECT_ROOT="$project" claude)
```

These hooks can save conversation text and a short checkpoint in plain text.  They require the project root as the working directory, a matching session ID, and a transcript in the project’s expected transcript directory.  They skip capture if the transcript path, working directory, or conversation records cannot be matched to the enrollment.  Launch individual sessions with the environment variable when you want capture.

To revoke enrollment, remove `.capture-enabled` from the project's notes store under `~/.claude/projects`.  The usual store name comes from the resolved project path with each character outside the ASCII letters and digits replaced by a hyphen.  If you have a `setup-notes-*` folder, run the health audit for the project to identify its notes location.  Uninstall keeps your notes and enrollment records.

## Housekeeping

Use the report to find broken links, missing metadata and dated reminders.  Add `--strict` to get a failing exit when reportable issues remain.  The normal run writes its report.  It does not move notes.

Read the report and back up the notes and quarantine before using `--apply`.  That option can rotate logs, quarantine old material and permanently delete expired quarantine entries.  Inspect `memory-repository` beside the memory folder when a note disappears.  No scheduled cleanup is installed.  The audit does not require topic links for its own report, the session and cleanup logs, dated session log archives or snapshots.  Reserve `meta/memory_health_report.md`, `meta/session_log.md`, `meta/memory_cleanup_log.md`, `meta/session_log_archive_YYYY-MM-DD.md` and `meta/session_snapshots/` for these records.  Keep your own Markdown notes in an indexed topic folder.
