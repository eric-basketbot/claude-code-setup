# Getting a second review

Decide what a reviewer should check and what can leave your machine.  A teammate can read a local patch without a provider.  The optional runner supports the Codex and Claude Code CLIs.  Gemini, CodeRabbit and Qwen are separate manual options.  There is no required vendor count.

Use the [review worksheet](check-a-review.md) to check a response against the requested behavior, including the tests.

## Inspect first

From a trusted Git checkout, use macOS Terminal or a Linux shell.  The advanced installer puts the runner in `~/.claude/scripts`.  Run it directly.  Its historical filename ends in `.sh` and the executable uses Python 3.

```sh
git status --short
~/.claude/scripts/cross-ai-review.sh --dry-run
```

The default shows the staged and unstaged tracked patches separately.  Check untracked files separately and stage only the specific new files you want to include.  Use `--base main` for committed changes since the common ancestor with main or `--commit` with a commit ID for a single commit.  Merge commits use the first parent.  The runner limits patches to 128 KiB of UTF-8 and rejects changes to binary files and submodule pointers.

Check both added and removed lines and filenames for anything you cannot share.  Keep sensitive material local.  The preview prints the patch to standard output and its SHA-256 to standard error.  An interactive terminal shows control characters as escapes.  Redirecting the preview saves the raw bytes.  Inspect a saved patch in a text editor.

## Request review after authorization

Use the same scope as the approved preview and paste its SHA-256 when prompted.  This example sends the patch and the focus question to both services.  Choose one name for one service.  Leave off `--reviewers` for local preview.

```sh
printf 'SHA-256 from the approved preview: '
read -r approved_sha
```

Then run the submission in the same shell.

```sh
~/.claude/scripts/cross-ai-review.sh --reviewers codex,claude --expect-sha256 "$approved_sha" --focus "Can keyboard focus become trapped when the menu closes?"
```

The runner recalculates the patch and requires the digest to match before starting any reviewer.  If the patch changes, preview it again and get fresh approval.  The digest covers the patch.  Include any focus question when deciding what to authorize.

Each CLI gets the same request through standard input in a fresh temporary folder.  The runner starts each selected CLI once, sequentially, with a 10-minute timeout per CLI.  Use compatible CLIs signed in to their intended accounts.  Calls may use paid quota.  The runner drops provider keys and custom configuration paths from the environment and rejects known endpoint overrides.  It keeps your home directory so each CLI can use its normal sign-in and may read local settings.  If you use a proxy, gateway or managed policies, verify where your CLI sends requests and what extra context it may load before approving a send.

For optional Claude reviews use Claude Code 2.1.345 or later.  For Codex reviews use codex-cli 0.172.0 or later.  The installed command syntax was checked with `--help` for codex-cli 0.172.0 and Claude Code 2.1.345.  The offline tests exercise the invocation with fake clients.  CLI versions and managed settings can affect isolation and authentication.  The runner requests tool and customization restrictions and withholds CLI diagnostics that may repeat the request.

## Decide what counts

| Result | Next step |
|---|---|
| A complete answer with a finding | Verify it against this revision |
| A complete answer with no findings | Check the scope and tests before approval |
| Missing tool, incomplete answer or failed command | Identify the gap before relying on review |
| Review of an older revision | Review the new changes |

A nonzero exit calls for inspection.  A zero exit after submission means each selected command returned a body with the requested completion line.  Read each answer and verify the findings and coverage against the files in scope.  A preview exit confirms only that a patch could be produced.

For the native Codex review command, use `codex exec review --uncommitted` for its standard scope.  For custom focus, give the scope and question together as the prompt, for example `codex exec review "Review the current uncommitted changes for keyboard focus after Escape."`  A title is a label.  Check `codex exec review --help` before relying on the local syntax.
