# Keep credentials local

Use each provider's documented sign-in method.  Keep personal accounts, project credentials and service permissions separate.  Avoid sharing home directories, transcripts or screenshots with account information.  Check the output of a dry run before sending a patch anywhere.

The [optional macOS broker](../scripts/keychain-exec.sh) illustrates a fixed mapping from a Keychain service to an approved program.  Inspect its service names, command paths and arguments before adapting it.  Validate a mapping without retrieving a credential in macOS Terminal from this checkout.

```sh
./scripts/keychain-exec.sh ai-config.global.GRAFANA_SERVICE_ACCOUNT_TOKEN GRAFANA_SERVICE_ACCOUNT_TOKEN --validate-only -- /opt/homebrew/bin/mcp-grafana -t stdio
```

Exit zero confirms the mapping only.  No key is needed for that check.  Never print a credential to verify one exists.  If a credential ever appears in a shared file, revoke or rotate it and check where else it may have been copied.

## Upgrading a project mapping

For a project-specific Grafana connection, use Keychain Access to create a password item named \`ai-config.myproject.GRAFANA_SERVICE_ACCOUNT_TOKEN\` for your macOS account.  Store the project's service token there.  Keep the global item separate.  In the project's existing broker command, replace the first two arguments with \`ai-config.myproject.GRAFANA_SERVICE_ACCOUNT_TOKEN GRAFANA_SERVICE_ACCOUNT_TOKEN\`.  Leave the command after \`--\` unchanged.

From this checkout, verify the new mapping in macOS Terminal before restarting the connection.

\`\`\`sh
./scripts/keychain-exec.sh ai-config.myproject.GRAFANA_SERVICE_ACCOUNT_TOKEN GRAFANA_SERVICE_ACCOUNT_TOKEN --validate-only -- /opt/homebrew/bin/mcp-grafana -t stdio
\`\`\`

After checking that the connection works, clear any obsolete exported variable and retire the old Keychain item if nothing else uses it.
