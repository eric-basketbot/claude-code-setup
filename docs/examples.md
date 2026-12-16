# Two fictional projects

These exercises use ordinary development tasks.  The examples below are sample briefs and expected results.  Try them in your own test project.

## A library website

A visitor can open the hours menu with a mouse but can't close it from the keyboard.  Give the assistant this brief.

> Let me open Hours with Enter, close it with Escape and continue from the Hours button.  Leave the other menus alone.  Add a keyboard test and show me the change locally.

Start with the failing test.  Check where focus lands when the menu closes.  Hiding the panel alone can leave keyboard focus on a link the user can no longer see.

| Action | Expected result |
|---|---|
| Tab to Hours, press Enter | The menu opens |
| Tab into the menu, press Escape | The menu closes and Hours has focus |
| Press Tab | The next visible control receives focus |

Save the acceptance steps in the project's testing notes.  A new session can run them without access to the original conversation.

## A drawing app

A theme preference should survive a reload.  A change to the interface colors must leave colors in saved drawings alone.  Two people can work in parallel if their tests use different browser profiles and output directories.

| Job | Input | Evidence to keep |
|---|---|---|
| Theme preference | A new browser profile | The selected theme after reload |
| Drawing regression | A fixture with a blue circle | The circle's color before and after switching themes |

Run both jobs against the same revision.  If the runner has one shared display, queue the jobs instead.  A skipped job leaves its question open.  Ask someone who hasn't seen the implementation to try the steps on the candidate build.  Record the revision they checked and leave the release decision with the owner.
