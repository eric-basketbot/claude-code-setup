# Can a fresh session find the right answer?

The library website has a menu called Hours.  A saved note says that pressing Escape returns focus to Search.  The keyboard test expects the Hours button.  Which one would you change?

Try this exercise before reading the answer.  The records below are fictional.  No installation, recording or external service is needed.

## Read the project notes

A small index gives a new reader a starting point.  The topic page tells them which decision applies.  The detailed note gives them enough evidence to check it.

| Open | Follow | What belongs there |
|---|---|---|
| `MEMORY.md` | Decisions | A link to `project/index.md` |
| `project/index.md` | Keyboard controls | The current decision and a link to the older one it replaced |
| `project/keyboard.md` | Hours menu | The affected control, expected result and source |
| `testing/index.md` | Keyboard check | Steps to reproduce and the last observed result |

Here are the records a search returned, in order.

| Project | Record | Text |
|---|---|---|
| Library website | Early sketch, retired | Send focus to Search when Hours closes. |
| Drawing app | Current shortcut guide | Escape cancels the color picker and returns focus to the canvas. |
| Library website | Approved interaction sheet, revision 2, item 4 | Escape closes the open Hours menu and returns focus to the Hours button. |

Try answering with just these records.  Which control gets focus on the library website?  What is the source?  What should happen when a visitor presses Escape a second time?

## Check the answer

Keep the test expectation for the Hours button.  Update the project note to cite revision 2, item 4.  The sketch is obsolete and the canvas belongs to a different project.  None of these records tells us what a second Escape should do.  Ask the owner before adding that behavior to a test.

A corrected entry in `project/keyboard.md` might look like this.

```markdown
---
name: Hours menu
description: Focus after closing the Hours menu
type: project
scope: on-demand
---

Escape closes the open Hours menu and returns focus to Hours.
Source: approved interaction sheet, revision 2, item 4.
Replaces the Search destination in the early sketch.
Second Escape is unspecified.
```

Link the note from `project/index.md` with a relative link to `keyboard.md` labelled Hours menu.  Keep the retired sketch in the project's history with its status visible.  Open the source again before relying on the note.  When a source goes missing, say which claim remains unverified.

## Check the structure separately

From the setup checkout in macOS Terminal or a Linux shell, run the [two-project setup exercise](memory-system.md#initialize-one-project).  That block sets `practice` to a temporary directory.  Keep that shell open.  After both audits succeed, run the next block in the same shell.  It uses the temporary folders from that exercise.

```sh
HOME="${practice:?Run the setup exercise first}/sandbox" AI_MEMORY_PROJECT_ROOT="$practice/library" \
  python3 -B "$practice/sandbox/.claude/hooks/memory_health_audit.py" --strict
```

A fresh second run should still report `green: 0 issues`.  It checks the structure, including links directly in `MEMORY.md`.  A correctly formatted note can still give a wrong answer.  Follow the links in the topic pages yourself and compare the text to the original source.

The pack uses the project directory you enrolled.  A second checkout has a different path.  Check which store it uses before assuming the two share notes.  The [sample library](../memory-system/library/README.md) shows what you can reuse elsewhere.
