# Optional tools

Start with one change and the tests you already use.  If you keep repeating a manual step, check the tool's documentation before installing an extension.

- [Claude Code memory](https://code.claude.com/docs/en/memory) explains where project instructions live.
- [Git worktrees](https://git-scm.com/docs/git-worktree) describes adding and retiring separate checkouts.
- [GitHub Actions concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) shows how to queue jobs that share a resource.
- [Deployment environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) explains approval options.

## Choose one tool for a recurring problem

| If you need to… | Look at | Try it first on |
|---|---|---|
| Find a phrase in the files you have now | [ripgrep](https://github.com/BurntSushi/ripgrep) | A project folder containing a current note and an old copy.  Inspect both paths. |
| Rank matches across Markdown notes | [QMD](https://github.com/tobi/qmd) | Two fictional projects with the same note title.  Restrict the collection and check the source after editing it. |
| Turn a recurring mistake into a check | [Compound Engineering](https://everyinc.github.io/compound-engineering-plugin/guides/ce-compound/) | A bug you can reproduce.  Decide whether a test, rule or short note would prevent a repeat. |
| Practice test-first development and review | [Superpowers](https://github.com/obra/superpowers) | A disposable checkout with one known failing test. |
| Inspect a page in a browser | [gstack](https://github.com/garrytan/gstack) | A local sample site, a clean browser profile and no production credentials. |
| Compare independent reviews | [Claude Consensus](https://github.com/AltimateAI/claude-consensus) | A patch you can share.  Confirm recipients, cost and revision before sending anything. |

Treat an index as another copy of the source.  Check what a tool stores, sends or changes before giving it real notes.  Try the [sample library](memory-system/library/README.md) with a plain text editor first.

No marketplace plugins are installed by these profiles.  Review any extension's permissions and license before adding it.  See [credits](CREDITS.md) for other projects that informed the pack.
