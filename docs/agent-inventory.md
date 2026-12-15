# Agent Inventory

[AI Hub](https://app.notion.com/p/40911ec5564481a3be29eb8bafdf8063) · [Agent Inventory](https://app.notion.com/p/43711ec5564481acb5dfd0304b07701d)

Run from this branch in a stable checkout with Python 3.11 or newer.
Use the same checkout path for future timer management. Do not run as root.
The CLI imports the existing agents_check.py and reads checks/agents.toml.
It never installs skills, invokes hooks, executes agent commands, replaces instruction
files, changes symlinks or edits the shared checks. Fedora uses the base discovery
paths and separate machine identity. Its local CLAUDE.md and Magpie stay independent.

## First Run

1. Create a private [Notion internal connection](https://www.notion.com/my-integrations) with read, insert and update content permissions. Grant access only to the **Agent Inventory** database using its Connections menu. The ChatGPT connection is separate. Keep the token out of chat, shell history and Git.
2. On each machine, use an existing checkout of this branch or clone it once into a new directory. If that directory exists, choose another unused location.

```sh
git clone --branch add/notion-agent-inventory --single-branch https://github.com/deathrashed/agents.git "$HOME/rd-inventory"
cd "$HOME/rd-inventory"
python3 --version
python3 scripts/agent_inventory.py
```

3. Review the local JSON, including component names. The default sends nothing. On a Mac with an older system Python, use a Python 3.11+ interpreter for every command. When ready, use the hidden prompt on each host. It creates an owner-only plaintext file at ~/.config/agent-inventory/token and refuses to overwrite a file. Keep that directory outside synced folders. For interactive checks you can instead inject NOTION_TOKEN from a secret manager. The timer uses the file.

```sh
python3 scripts/agent_inventory.py --setup
python3 scripts/agent_inventory.py --check
python3 scripts/agent_inventory.py --apply
python3 scripts/inventory_schedule.py preview
python3 scripts/inventory_schedule.py install
```

The installer checks read access without the interactive token before enabling a six-hour user schedule. The first apply checks write access. Only run install after apply succeeds. macOS uses a LaunchAgent on login and at intervals. Fedora and CachyOS use a user timer while the user manager runs. No system-wide changes. The scheduled command uses the full checkout and interpreter paths. Use a trusted checkout. Remove the timer before moving it or changing Python paths.

## Coverage

| Local profile | Detection | Notes |
| --- | --- | --- |
| m3 | Darwin | Includes existing m3 path overrides |
| fedora | os-release ID fedora | Independent Claude configuration |
| cachy | os-release ID cachyos | Existing CachyOS overrides |

Use --machine fedora, --machine m3 or --machine cachy on either script for a manual override. Use only one host per profile per database. Multiple hosts using one profile share a key space.

Skill discovery checks direct child SKILL.md files in the repository map, including linked directories. Multiple copies with the same declared skill name on one machine are grouped. Clients reflect possible search paths, not proof of use. Names mentioned only in prose are excluded. To include extra skill stores, create ~/.config/agent-inventory/roots.toml with the actual parent directories. For example, replace the example path below. Custom roots have client label custom.

```toml
skill_roots = ["~/example/skills"]
```

Magpie detection checks ~/.config/magpie and ~/.magpie for presence only. No router state is changed. The scanner reads supported JSON, JSONC and TOML paths in the map. It indexes top-level MCP names, configured plugins and marketplaces, model names, hook events, hook directory filenames, instruction files and Markdown rules. It cannot infer enabled state, effective routing, hosted tools, nested project settings or compatibility from a file. It does not scan full home directories. Review private names before authorising sync. Unsupported names may be skipped.

## Data and Recovery

Only the dedicated Agent Inventory data source is queried and written. For another workspace, change SOURCE and match its schema first. The machine, category and component name determine the key. Clients, status and SHA-256 fingerprints for skills, rules and instruction files track changes. Configuration values, hook commands, raw file contents and absolute paths are excluded. Metadata such as server names may still be sensitive. Manual compatibility, lifecycle and notes are never overwritten. Recheck compatibility when clients or fingerprints change.

Default sync creates and updates. Missing entries stay untouched because mounts or routers may be offline. After verifying the roots, use --check --mark-missing then --apply --mark-missing to mark absent entries without deletion. A later detection restores the state. Never use this mode on a partial scan. Change Log shows last edits rather than immutable history. Set Lifecycle to Deprecated manually to retire a tool.

A local lock protects a single host. Rate limits back off. Other failures stop the run without replaying ambiguous creates. If a write fails, wait for Notion to settle, inspect the target, then run --check before retrying. Duplicate managed keys halt the run. A 401 suggests checking the token. For 403 or 404 check the connection and database access. Inspect Linux status with systemctl --user status rd-agent-inventory.timer and journalctl --user -u rd-agent-inventory.service. On macOS inspect ~/Library/Logs/rd-agent-inventory.log.

## Removal and Tests

```sh
python3 scripts/inventory_schedule.py remove
python3 -m unittest discover -s tests -p test_agent_inventory.py
```

Removal disables the user schedule and removes matching unit files only. Revoke the connection and remove the local token separately when no longer needed. Tests use temporary homes and a simulated paginated Notion API.

[Notion data source queries](https://developers.notion.com/reference/query-a-data-source) · [Create page](https://developers.notion.com/reference/post-page)
