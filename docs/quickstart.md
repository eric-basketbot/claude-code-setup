# Try the pack

Run these commands from the setup checkout in macOS Terminal or a Linux shell.  Check `python3 --version` (3.9 or later), `node --version` (18 or later) and `git --version`.  Use an existing Claude Code installation for the hooks.  No second account is needed.  For optional external reviews use Claude Code 2.1.345 or later or codex-cli 0.172.0 or later.  Check [the review instructions](review-panel.md) before sharing any code.

## Try it without changing your usual settings

```sh
trial="$(mktemp -d)"
HOME="$trial" ./install.sh --starter --dry-run
HOME="$trial" ./install.sh --starter
cat "$trial/.claude/rules/working-agreement.md"
HOME="$trial" ./install.sh --advanced --dry-run
```

The first preview lists two file hooks, one rule, the settings file and the installation record.  The last preview adds the review tool, project notes utilities, more rules and context display.  It leaves the trial on Starter.  The trial folder is disposable.  All the HOME changes above apply to one command at a time.

## Install on your account

Use `./install.sh --starter` or `./install.sh --advanced`.  With no profile flag, the installer chooses Starter.  Advanced includes Starter.  Adding Starter later leaves advanced tools in place.  Restart open sessions and inspect the installed working agreement.  Settings apply across projects for this user.

Changes to existing settings are backed up under `~/.claude/setup-backups/`.  The installer requires real files and directories for the paths it manages under `~/.claude`.  A conflicting file stops the install before copying.  Compare it first.  Use `--force --dry-run` with your selected profile to preview replacement, then `--force` only if you want to replace that file set.  Keep your own backup.

## Coming from an earlier install

Upgrading from 2.0 Advanced?  In macOS Terminal or a Linux shell, start in the 2.1 setup checkout.  The installer treats changed files as conflicts, including the previous audit script.  Preview every proposed replacement without writing anything.

```sh
./install.sh --advanced --force --dry-run
```

Expect to see the changed audit script and its backup location.  Compare any other proposed replacements with your own copies.  Stop if you need to preserve local edits.  After saving a separate backup and approving the entire list, run `./install.sh --advanced --force` from the same checkout.  This replaces conflicting pack files.  Restart open sessions and repeat the [notes exercise](memory-system.md#initialize-one-project) in a temporary home.  Starter users can read the new exercises without reinstalling.

Review your existing rules, event hooks, provider wrappers and scheduled tasks first.  Earlier files in `~/.local/bin` and previously wired capture hooks remain until you retire them.  The installer cannot turn off an older paid fallback or undo a preexisting account setting.  The [legacy adapters](../wrappers/README.md) are separate from the profiles.  Start with a trial home to compare versions.

## Verify or remove

Run `python3 -B -m unittest discover -s tests` and `python3 -B tests/test_cross_ai_review.py` from the checkout.  The tests use disposable directories and fake reviewers.  They do not verify logins.

Preview removal with `./install.sh --uninstall --dry-run`.  Use `./install.sh --uninstall` to remove unchanged files and matching hook entries recorded by this version.  This covers both profiles.  Local edits, notes, backups and unrelated settings stay in place.  Scripts still named by a retained hook or status line stay installed.  Once you remove those settings entries, rerun uninstall to remove the remaining recorded scripts.  To restore a file replaced with `--force`, compare its saved copy before restoring manually.  Check for other rules that still reference removed hooks.
