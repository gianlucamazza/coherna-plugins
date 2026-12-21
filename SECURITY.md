# Security policy

## Reporting a vulnerability

Please report security issues privately by email to info@gianlucamazza.it, with "Security" in the subject. Do not open a public issue.

This covers:
- the plugin and skills in this repository;
- the Coherna MCP server at https://coherna.gianlucamazza.it/mcp;
- its OAuth authorization.

Include the steps to reproduce, the affected version (the `version` in `plugins/coherna/.claude-plugin/plugin.json`) and the impact you see.

## Supported versions

Only the latest release is supported. Fixes ship as a new version: published release tags are never moved or deleted.

## Verifying a release

Each release publishes `SHA256SUMS` next to the plugin archives. Check them with:

```sh
sha256sum --check SHA256SUMS
```

Releases built by the release workflow also carry a GitHub build provenance attestation (`gh attestation verify <file> --repo gianlucamazza/coherna-plugins`). Versions 0.2.6 and 0.2.7 were built by hand while GitHub Actions was unavailable and have no attestation.
