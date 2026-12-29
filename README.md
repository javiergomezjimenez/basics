# basics

Personal configuration and agent instructions shared across my machines.
Portable pieces (instructions, skills, LaTeX, Zed) are kept apart from the
OpenCode-specific configuration so other agent tools can reuse them.

## Layout

```text
basics/
├── agents/
│   ├── AGENTS.md              # global agent instructions
│   ├── skills/                # personal skills (portable, one folder per skill)
│   └── opencode/
│       ├── opencode.json      # OpenCode permission policy and MCP servers
│       └── plugins/           # OpenCode plugins
├── latex/
│   └── .latexmkrc             # global latexmk configuration
└── zed/
    ├── settings.json
    └── keymap.json
```

- `agents/AGENTS.md` and `agents/skills/` are plain Markdown and scripts, not
  tied to OpenCode. Symlink `agents/skills/` to `~/.agents/skills` (and
  `agents/AGENTS.md` to `~/.config/opencode/AGENTS.md` for OpenCode).
- `agents/opencode/` holds everything specific to OpenCode: the permission
  policy, MCP servers and plugins. Its files are symlinked into
  `~/.config/opencode/`.
- `latex/.latexmkrc` is symlinked to `~/.latexmkrc`.
- `zed/` is symlinked into Zed's configuration directory (`~/.config/zed` on
  macOS and Linux, `%APPDATA%\Zed` on Windows).

## Installation

Step-by-step setup for macOS, Linux and Windows lives in the Lōgos workspace
guide `docs/basics-setup.md`. Clone this repository (for example into
`~/Documents/basics`) and follow that guide; a `git pull` then updates every
configured machine.

## License

MIT. See [LICENSE](LICENSE).
