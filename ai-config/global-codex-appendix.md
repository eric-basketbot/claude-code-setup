## Codex-specific appendix

These instructions describe Codex capabilities and paths that do not have a
literal Claude equivalent. They are maintained in the Claude-owned sync source
and appended to the shared global rules during generation.

### Model selection

- Use the default model for routine engineering work.
- Increase reasoning effort for architecture, risky refactors, and deep review.
- Use a lighter profile for repetitive, low-risk work when one is configured.
- Codex profiles live in `~/.codex/config.toml` under `[profiles.<name>]`.

### Shared role and workflow skills

- Cross-host skills are authored under `~/.claude/skills/` and exposed to Codex
  through directory symlinks under `~/.codex/skills/`.
- Third-party packs available as native plugins are installed and updated by
  each host instead of being copied. Superpowers and Expo follow this rule.
- Codex-only native skills may remain real directories under `~/.codex/skills/`.
- Do not add a second physical copy under `~/.agents/skills/`; duplicate scanner
  roots make skill selection ambiguous.
- See `~/.codex/SYNC.md` for the current topology and maintenance commands.

### Project notes

Use the current project's documentation.  Keep personal notes and transcripts private.  Verify which files each tool loads in a fresh session.  A shared set of rules does not require sharing conversation history.

### Handoffs

Record the change, branch, open questions and exact checks already run.  Leave the release decision with the owner.
