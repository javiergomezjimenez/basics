# basics

Personal configuration files shared across all my machines.

## Structure

```text
basics/
├── .latexmkrc                 # global latexmk configuration
├── opencode/
│   ├── opencode.json          # MCP CodeGraph, skills and permission policy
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

On Linux the same commands work. On Windows, use PowerShell (symbolic links
need Developer Mode or an elevated shell):

```powershell
$REPO = "$HOME\Documents\basics"

New-Item -ItemType Directory -Force "$HOME\.config\opencode", "$env:APPDATA\Zed" | Out-Null

New-Item -ItemType SymbolicLink -Path "$HOME\.latexmkrc"                     -Target "$REPO\.latexmkrc"
New-Item -ItemType SymbolicLink -Path "$HOME\.config\opencode\opencode.json" -Target "$REPO\opencode\opencode.json"
New-Item -ItemType SymbolicLink -Path "$HOME\.config\opencode\AGENTS.md"     -Target "$REPO\opencode\AGENTS.md"
New-Item -ItemType SymbolicLink -Path "$env:APPDATA\Zed\settings.json"       -Target "$REPO\zed\settings.json"
New-Item -ItemType SymbolicLink -Path "$env:APPDATA\Zed\keymap.json"         -Target "$REPO\zed\keymap.json"
```

Zed reads its configuration from `~/.config/zed` on macOS and Linux, and from
`%APPDATA%\Zed` on Windows. If you cannot create symlinks, copy the files
instead and repeat the copy after each `git pull`.

## Permissions

`opencode/opencode.json` is the single permission policy for every OpenCode
client on the machine: the Rune desktop app, its bundled CLI, and the
`opencode` agent that Zed launches over ACP. All of them read
`~/.config/opencode/opencode.json`, which is a symlink into this repository, so
a `git pull` updates the policy everywhere at once.

What the policy does:

- **Project boundary.** Anything outside the active project asks first
  (`external_directory: ask`). A few local directories are allowed so the
  agent can keep its own notes and plans.
- **Secrets.** `.env`, SSH, GPG, AWS, GitHub CLI, Docker and Kubernetes
  credentials are denied to the `read` tool. `.env.example` stays readable.
- **Self-modification.** The agent cannot edit this file or anything under
  `~/.config/opencode`.
- **Shell.** Every command asks, except read-only inspection (`pwd`, `ls`,
  `rg`, `git status`/`diff`/`log`/`show`) and `git add`/`git commit`, so
  changes are committed without a prompt. `git push` still asks.
- **Hard limits.** The `policies` block denies `sudo`, `rm -rf /`,
  `rm -rf ~`, force-push and secret reads even if an approval was saved
  earlier.

Caveats:

- `shell` runs with the host user's filesystem, process and network
  authority. It is not a sandbox. The `.env` rules apply to the `read` tool,
  not to `rg` or the `grep` tool.
- Rules match on paths. The two `edit` denies use
  `$HOME/Documents/basics/opencode/...`; if you clone the repository somewhere
  else, update them (this is the same assumption as the `skills` entry).
- Approving a request with "Always" saves a project-scoped `allow` rule. It
  never overrides a `deny`.
- Some hard limits are POSIX-only: `sudo` and `rm -rf` do not exist in
  PowerShell, so those rules never match on Windows. Add the PowerShell
  equivalents (`Remove-Item -Recurse -Force`, `rmdir /s /q`) for Windows
  machines.
- The `~/.local/share/opencode/files` allow is the XDG data directory; it is
  inert on Windows, where OpenCode stores its data elsewhere.

## Adjusting

- Change the policy in `opencode/opencode.json`, commit, and pull on the other
  machines. The server watches `~/.config/opencode`, but the real file lives in
  this repository, so a change may not apply until OpenCode is restarted.
- Per-project exceptions go in that project's own `opencode.json`. Global
  rules are applied after project rules, so a project can narrow the policy but
  not relax it.

## Notes

- Skills are loaded from `opencode/skills` through the `skills` array in
  `opencode/opencode.json`. Update that path if you clone the repository
  somewhere else.
- `.template` is hidden and is not registered as a skill.
- No secrets are stored in this repository. Use environment variables
  (`{env:VARIABLE}`) for credentials.

## Security

- `zed/settings.json` sets `agent.tool_permissions.default` to `"deny"` and
  `session.trust_all_worktrees` to `false`: Zed's native agent is fully locked
  down. These settings only apply to Zed's native agent, not to external agents
  (OpenCode, Claude Code, Codex), which enforce their own permissions.
- Review these values before reusing this configuration.

## License

MIT. See [LICENSE](LICENSE).
