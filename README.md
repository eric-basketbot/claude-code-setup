# A practical setup for coding assistants

Version 2.1

Start with a small change you can check yourself.  If you ask for a keyboard shortcut, try it from the keyboard.  If a second person reviews the change, give them the same version you tested.  Keep the decision to publish separate.

This pack gives Claude Code a local set of rules and hooks.  The advanced profile adds an optional patch reviewer for Claude Code and Codex, plus tools for keeping project notes separate.  The [18 companion patterns](https://github.com/eric-basketbot/claude-novel-patterns) also work with other editors and a human reviewer.

## Try a five-minute exercise

You can start with any of these, even without an account.

- [Find the current decision](docs/notes-practice.md) when a search returns a retired sketch and a rule from another project.
- [Open the sample library](memory-system/library/README.md) to see how a project-specific bug becomes a check you can reuse.
- [Check a review](docs/check-a-review.md) that sounds right but might describe an older patch.

See [optional tools](upstream-skills.md) if you need help with search, testing or review.

## Choose a profile

| | Starter (default) | Advanced |
|---|---|---|
| Working agreement and file checks | Included | Included |
| Context monitor and status line | | Included if compatible with your settings |
| Review a Git patch | Read it yourself | Preview locally, then choose reviewers |
| Project notes | Use your project docs | Optional separate local folders and audit |
| Conversation copies | Off | Off unless you opt in for a project |
| Automatic paid retries or publishing | Off | Off |

### Try it locally

Use macOS Terminal or a Linux shell with Bash, Git, Python 3.9 or later and Node.js 18 or later.  Claude Code runs the hooks.  From the directory where you keep checkouts, run

```sh
git clone https://github.com/eric-basketbot/claude-code-setup.git
cd claude-code-setup
./install.sh --starter --dry-run
```

Check the proposed files under `~/.claude`.  The preview ends with “No files changed.”  To install the starter profile, run `./install.sh --starter` and restart your sessions.  For a completely isolated trial, follow the [quickstart](docs/quickstart.md).

The installer works on local files.  It never signs in to a provider, sends a patch, installs scheduled tasks or changes a remote.  The hooks check selected file operations for suspicious text.  They have exclusions and can miss things.  Keep access permissions narrow.

## Using a second reviewer

Run `./install.sh --advanced --dry-run` from this checkout.  After reviewing the list, run `./install.sh --advanced`.  In a project with tracked edits, inspect the actual patch before choosing any service.

```sh
git status --short
~/.claude/scripts/cross-ai-review.sh --dry-run
```

New untracked files are excluded.  A patch can include sensitive **deleted** lines.  Check both sides before authorizing review.  See [how the reviewer works](docs/review-panel.md) for the scope options, costs and limits.

## What to read next

- [Two worked examples](docs/examples.md) cover a keyboard issue and two test jobs running at once.
- [Project notes](docs/memory-system.md) explains what stays on disk and how to check it.
- [Separate worktrees](docs/multi-session-worktrees.md) covers parallel edits, dependencies and cleanup.
- [Planning](docs/planning-by-harvest.md) and [handoffs](docs/implementation-fallback.md) cover who owns each decision.
- [Credentials](docs/secrets.md) and [configuration](docs/config-audit-and-sync.md) cover optional integrations.
- [Release checks](docs/release.md) covers offline tests, privacy review and sign-off.

See [changes from the previous version](CHANGELOG.md), [credits](CREDITS.md) and [license](LICENSE).
