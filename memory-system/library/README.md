# A small library of reusable checks

A project note answers “Where should focus go on this page?”  A library entry answers “How do I test focus on any page?”  Only the second answer travels well.

The two examples below are ordinary Markdown files.  Read them here or copy a check into your own test plan.  The installer leaves this folder in the checkout.  It does not index your projects, upload notes or run the checks.

| When you see this | Open | Bring |
|---|---|---|
| A menu disappears but the keyboard stops working | [Follow the focus](focus.md) | A keyboard and the approved focus destination |
| A setting appears to save until you reload | [Check what survived](reload.md) | A disposable profile and a sample document |

## Decide where a lesson belongs

1. If you can reproduce a failure and state the expected result precisely, put a regression test in that project.
2. If a decision depends on one project, leave the reason and its source in the [project notes](../../docs/notes-practice.md).
3. When a method helps a second project, write a short check from scratch.  Use invented inputs.  Remove private names, screenshots, transcripts and project rules.  If the method itself is sensitive, keep it private.
4. Ask a new reader to try the check on a different example.  Have them explain when it would give a misleading answer.

Give each entry an owner.  When the behavior or reference changes, the owner should repeat the check.  Update the entry and its links together.  Retire it from the active list when it no longer applies and point readers to its replacement.

A search result only tells you that some text matched.  Open the current file, confirm which project it belongs to and check its source.  An index may still contain text from an earlier version.  Treat a private search index as another copy of the material it contains.
