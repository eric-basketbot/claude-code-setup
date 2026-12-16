# Optional adapters

These are separate from both installer profiles.  The [advanced reviewer](../docs/review-panel.md) uses a bounded patch.  The older adapters in this folder have broader access.  Inspect their options and the installed CLIs before deciding whether to use them.

| File | Access and cost |
|---|---|
| `chatgpt-plan` | Uses the signed-in Codex CLI in read-only mode.  The request can use the current provider's quota. |
| `glm-review` | Requires a compatible CLI and a separate provider credential.  Can read project files. |
| `kimi-review` | Uses a native CLI in a disposable worktree.  It can run tools.  The worktree is not a security sandbox.  A separate paid retry is off by default. |

Use disposable public fixtures only when evaluating these integrations.  The native CLI can have its own billing preferences.  Review account settings and keep `KIMI_API_FALLBACK` unset.  Setting it to `1` with a valid paid key authorizes a separate paid request on a recognized quota refusal.  Avoid setting it in your shell profile.

The public examples do not require Gemini, CodeRabbit or any specific number of services.  If you use another reviewer, send only approved material, record exactly what it received and confirm it finished.
