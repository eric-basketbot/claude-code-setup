# A clean review of the wrong change

A teammate asks for two things.  Escape should close the Hours menu and return focus to its button.  A keyboard test should catch a future failure.

You receive this review.

> Checked the close handler in `hours.js`.  Escape hides the menu.  No issues found.

Would you publish the change?  Compare the two versions before deciding.

| | Earlier preview | Current candidate |
|---|---|---|
| File list | `hours.js` | `hours.js` and `hours.test.js` |
| Handler | Hides the menu | Hides the menu and focuses Hours |
| Test | No test change | Checks that the menu is hidden |

## Decide what the response establishes

The review mentions a behavior both versions share.  It does not establish which one the reviewer saw.  The test in the current candidate would still pass if the focus call disappeared.  Asking more people whether the menu closes will not answer the focus question.

Add an assertion to `hours.test.js` that the Hours button has focus after Escape.  Keep the existing visibility check.  Preview the revised patch with both files and ask for a fresh review.  Request evidence for each outcome.

| Requested behavior | Evidence to ask for |
|---|---|
| Escape closes Hours | Start on a menu item, press Escape and check that the menu closes. |
| Focus returns to Hours | Check the focused element immediately after Escape. |
| The test catches a regression | In a disposable copy, remove only the focus call.  The focus assertion should fail.  Restore the call and run the same test again. |

## Check a real patch locally

In macOS Terminal or a Linux shell, start in the trusted Git checkout you are reviewing.  These read-only commands show the checkout, branch, current commit and local changes.  Use a repository with at least one commit.

```sh
git rev-parse --show-toplevel
git status --short --branch --untracked-files=all
git rev-parse HEAD
git diff --cached --name-only
git diff --name-only
```

The last two lists show staged and unstaged tracked changes.  A new file marked `??` by `git status` is in neither list.  If it belongs in the review, inspect and stage that file by name, then preview again.  For committed changes, record the intended base and head and use the [matching review scope](review-panel.md#inspect-first).  Local paths can identify the author.  Keep them off public reports.

With the Advanced profile installed, preview locally in the same checkout.

```sh
~/.claude/scripts/cross-ai-review.sh --dry-run
```

The default preview covers local tracked changes.  Read the actual patch and check both sides for private text.  The [approval step](review-panel.md#request-review-after-authorization) checks that the patch bytes still match the preview before submission.  It cannot tell you that the checkout was right, the reviewer read every change or anyone ran a test.

## Save the result

Copy this table into a private review note.  Start a new one if the patch changes.  Avoid sending a local path or a private report to another service.

| Question | Example answer |
|---|---|
| What was requested? | Close the menu and restore keyboard focus. |
| Which change did the review cover? | Unconfirmed.  The reply mentions only the close handler. |
| What was actually run? | No test evidence supplied. |
| What remains open? | Check both files on the current revision and demonstrate the failing focus assertion. |

The starter profile works with a human reviewer and the same table.  An incomplete review stays open.  See [Follow the focus](../memory-system/library/focus.md) for the manual check and the [Git diff reference](https://git-scm.com/docs/git-diff) for comparing revisions.
