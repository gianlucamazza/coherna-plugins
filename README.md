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

This repository is the only builder of the plugin archives. The skills are written in the Coherna repository and copied here. Fetch that repository, then run `python3 scripts/sync_skills.py ../coherna` to copy them from its `origin/main`. Add `--check` to compare without writing. Raise both plugin versions when the skills change. The Coherna repository also compares them every night.

Run `python3 scripts/eval_skills.py` after changing a skill. It tests activation, citations, proposals and an injected instruction against [synthetic answers](evals/README.md).

Run `claude plugin validate ./plugins/coherna --strict` and `claude plugin validate . --strict`. Build both archives with `python3 scripts/package_plugins.py`. Generated archives and checksums are in `dist/`.

The MIT license covers the plugin files and skill text. It does not grant rights to the Coherna name, logo, hosted service, backend or user data. Both icon variants and the Atlas video are copyright Gianluca Mazza, all rights reserved.
