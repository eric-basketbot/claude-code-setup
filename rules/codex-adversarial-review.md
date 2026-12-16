# Reviewing changes

<!-- panel-version: 2026-12-16.1 -->
<!-- Implements multi-ai-harness-v2 -->

1. Establish the task, the Git revision and the files to check.  Inspect untracked files separately.
2. Ask a fresh reviewer to identify concrete defects, give a location and describe a test.  Keep other reviews out of the request.
3. Use the local patch preview before requesting any external review.  Send only authorized material.  Preserve focus questions in the actual prompt.
4. Verify that the answer covers the intended change.  Missing answers, service limits and skipped tests still need a decision.
5. Verify findings against the files, record open issues, and identify any changes made since review.  Get explicit approval before publication.

## History of panel composition

- **2026-12-16.1**  The owner chooses reviewers for each change.
