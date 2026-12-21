<picture>
  <source media="(prefers-color-scheme: dark)" srcset="scripts/icon-dark.png">
  <img src="plugins/coherna/.claude-plugin/icon.png" width="72" height="72" alt="">
</picture>

# Coherna

Plan your day, trace a decision, catch up on discussions and prepare a handover with [four read-only skills](plugins/coherna/README.md). With **Read and propose**, a fifth skill submits changes for human approval.

[Plugin previews](https://github.com/gianlucamazza/coherna-plugins/releases) · [Connect your workspace](https://coherna.gianlucamazza.it/en/help/mcp)

These previews are available for custom installation. A preview does not imply directory approval.

## Claude Code

Run these commands in Claude Code and follow the OAuth prompt for Coherna.

```text
/plugin marketplace add gianlucamazza/coherna-plugins
/plugin install coherna@coherna-plugins
```

If you already connected Coherna, check the available tools before adding a second connection. Install each skill once.

## ChatGPT and Codex

The build script generates a separate OpenAI plugin archive with the same skills and remote MCP endpoint. An account with custom plugin access can upload the archive. For a manually configured assistant, use the [connection guide](https://coherna.gianlucamazza.it/en/help/mcp). Keep local agent credentials separate from personal OAuth connections.

## Maintainers

This repository is the only builder of the plugin archives. The skills are written in the Coherna repository and copied here. Fetch that repository, then run `python3 scripts/sync_skills.py ../coherna` to copy them from its `origin/main`. Add `--check` to compare without writing. Raise the plugin version when the skills change. The Coherna repository also compares them every night.

The same script copies the Coherna MCP tool contract to `scripts/mcp-contract.json`: its version (`MAJOR.MINOR`) and the tools each kind of connection lists. Run `python3 scripts/check_tools.py` to check that the skills, the evals and the review cases name only tools of that contract. Run it with the other checks before a release. A new contract MAJOR means a tool may have changed: read its entry in Coherna's `docs/ops/integrations/mcp-contract.md` before releasing.

Run `python3 scripts/eval_skills.py` after changing a skill. It tests activation, citations, proposals and an injected instruction against [synthetic answers](evals/README.md).

Run `claude plugin validate ./plugins/coherna --strict` and `claude plugin validate . --strict`. Build both archives with `python3 scripts/package_plugins.py`. Generated archives and checksums are in `dist/`. CI runs the same checks on every pull request.

### Releases

One version covers both packages: `version` in `plugins/coherna/.claude-plugin/plugin.json` and in `scripts/openai.json` must match. Claude Code users receive a change only when that version changes, so CI refuses a change to a distributed file once its version has a tag. `python3 scripts/check_release.py` runs the same check locally.

To release, raise the version in both files and update `publication.release_notes` in the same pull request. Merging it to `main` makes it available to Claude Code users at once. The release workflow then tags that commit `v<version>`, publishes both archives with `SHA256SUMS` and attests their build provenance. Check an archive with `gh attestation verify <archive> --repo gianlucamazza/coherna-plugins`. A merge that keeps the version publishes nothing. Uploading to the OpenAI and Anthropic directories stays manual.

The MIT license covers the plugin files and skill text. It does not grant rights to the Coherna name, logo, hosted service, backend or user data. Both icon variants and the Atlas video are copyright Gianluca Mazza, all rights reserved.
