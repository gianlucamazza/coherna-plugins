# Coherna plugins

This repository distributes the [Coherna plugin](plugins/coherna/README.md) and its four workspace skills. It is a preview release. Directory approval and hosted sign-in are separate from installing these files.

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

Run `claude plugin validate ./plugins/coherna --strict` and `claude plugin validate . --strict`. Build both archives with `python3 scripts/package_plugins.py /path/to/authorized-icon.png`. The icon must be a square PNG. Generated archives and checksums are in `dist/`.

The MIT license covers the plugin files and skill text. It does not grant rights to the Coherna name, logo, hosted service, backend or user data. The brand icon is supplied separately at build time.
