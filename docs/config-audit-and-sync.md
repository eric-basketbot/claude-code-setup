# Sharing rules across tools

Keep a short working agreement in one place.  Put each tool's invocation details in that tool's configuration.  Open a fresh session and ask each tool to identify the rule it loaded.

The [manifest template](../ai-config/sync-manifest.json.template), [topology template](../ai-config/topology.json.template), [sync utility](../scripts/sync-ai-config.py) and [configuration audit](../skills/ai-config-audit/SKILL.md) are reference material.  Neither installation profile configures them.  The templates describe an example environment with optional roles and dependencies.  Review all paths and remove missing integrations before adapting them.

From the checkout, review the available settings with `python3 -B scripts/sync-ai-config.py --help`.  Save copies of destination files.  Compare the generated output in a test account before writing to your usual configuration.  Verify a deliberate mismatch in a disposable copy produces a finding, then restore it and check again.  Treat an empty scan or a failed check as incomplete.

The optional audit assumes you maintain a matching review skill in the second editor.  If you use that check, copy the version comment from the [review rule](../rules/codex-adversarial-review.md) into your own `~/.codex/skills/adversarial-review/SKILL.md` after checking that the two policies agree.  Neither profile installs that skill.  The shared agreement and its consumers use the identifier in the topology template.  Missing files and different versions produce findings.
