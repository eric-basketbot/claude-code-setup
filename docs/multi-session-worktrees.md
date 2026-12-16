# Parallel sessions

Use a different checkout for each task.  From your practice repository in macOS Terminal or a Linux shell, check whether `main` is the revision you want.  Local main can be behind a remote.  If the revision is correct and the task branch and directory are available, run the example below.

```sh
git worktree list
git worktree add --no-track ../keyboard-work -b practice/keyboard main
git -C ../keyboard-work status --short --branch
```

Look for `practice/keyboard` in the second checkout.  Start the task session from that checkout.  Do not reuse a directory or branch assigned to another session.

Install dependencies separately.  Keep secrets, browser profiles, output folders and test data separate.  If two jobs compete for one resource, queue them.  The [drawing example](examples.md) shows how to split tests that can run at the same time.

Before cleanup, check untracked and ignored files, local commits and open sessions.  An apparently clean worktree can hold an ignored file you still need.  Keep unfinished work in place.  Remove only a checkout the owner has confirmed is no longer needed.

Use the [project setup instructions](../project-overlay/multi-session-worktrees/scripts/README.md) to add the worktree practice to your project or retire an older overlay.  See the [Git worktree reference](https://git-scm.com/docs/git-worktree).
