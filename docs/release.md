# Before sharing a change

Run from the setup checkout in macOS Terminal or a Linux shell.

```sh
python3 -B -m unittest discover -s tests
python3 -B tests/test_cross_ai_review.py
./sanitize-check.sh
git status --short
git diff --check
git diff --cached --check
```

The scanner defaults to the setup checkout that contains the script.  It includes hidden and untracked files, skips root Git metadata, and flags nested repositories and symlinks without following them.  It reports locations without printing matched text.  For a sensitive path, it reports the nearest safe parent.  A clean scan returns 0.  Items to inspect return 1.  An unreadable path, an invalid text file or a scan with no material to inspect returns 2.  The generic checks look for certain credential formats and identifiers.  They can miss sensitive content.

Keep project-specific words outside **every** checkout.  To check a second tree, use `./sanitize-check.sh ../claude-novel-patterns`.  For a private list of one literal per line, use `./sanitize-check.sh --private-terms "$HOME/.config/release-terms.txt"` after creating that local file.  An empty or unreadable list fails the scan.

Read the entire candidate, including hidden files, images and examples.  Inspect the outgoing commit history separately.  Removed text may still appear in patches or older commits.  Keep sensitive designs, unpublished inventions, customer details, logs and personal configuration out of the release.  Replace doubtful examples with unrelated exercises.

Record the exact revision, checks, open issues and destination.  Wait for the owner's explicit approval of that version before publishing.  Recheck if anything changes.  After publication, inspect the public result from a signed-out session.
