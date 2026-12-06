# basics

Personal configuration files shared across all my machines.

## Structure

```text
basics/
├── .latexmkrc                 # global latexmk configuration
├── opencode/
│   ├── opencode.json          # MCP CodeGraph + skills
│   ├── AGENTS.md              # global OpenCode instructions
│   └── skills/
│       └── .template/SKILL.md
└── zed/
    ├── settings.json
    └── keymap.json
```

## Requirements

- OpenCode V2.
- CodeGraph installed and available in `PATH` (`codegraph`). The OpenCode MCP server uses it.
- Zed.

## Installation

Clone the repository wherever you prefer, then create the symlinks:

```sh
REPO="$HOME/Documents/basics"   # change this to your clone path

mkdir -p "$HOME/.config/opencode" "$HOME/.config/zed"

ln -sfn "$REPO/.latexmkrc"             "$HOME/.latexmkrc"
ln -sfn "$REPO/opencode/opencode.json" "$HOME/.config/opencode/opencode.json"
ln -sfn "$REPO/opencode/AGENTS.md"     "$HOME/.config/opencode/AGENTS.md"
ln -sfn "$REPO/zed/settings.json"      "$HOME/.config/zed/settings.json"
ln -sfn "$REPO/zed/keymap.json"        "$HOME/.config/zed/keymap.json"
```

## Notes

- Skills are loaded from `opencode/skills` through the `skills` array in `opencode/opencode.json`. Update that path if you clone the repository somewhere else.
- `.template` is hidden and is not registered as a skill.
- No secrets are stored in this repository. Use environment variables (`{env:VARIABLE}`) for credentials.

## Security

`zed/settings.json` sets `agent.tool_permissions.default` to `"allow"` and `"trust_all_worktrees": true`. Review and adjust these values before reusing this configuration.

## License

MIT. See [LICENSE](LICENSE).
