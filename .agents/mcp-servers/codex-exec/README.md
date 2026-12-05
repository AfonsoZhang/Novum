# agy-codex

Antigravity’s Codex plugin, MCP server and worker CLI are maintained together
in the standalone `agy-codex` repository. In the standard local layout, the source and
installation guide are in the sibling checkout at `../agy-codex/README.md`
(relative to the Novum root).

Install from that checkout with `uv tool install .`, then run
`bash install.sh --host antigravity` from Novum to register the plugin.
For Claude Code, use `--host claude`. Existing thread and job IDs remain valid.
