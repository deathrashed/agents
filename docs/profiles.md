# Global profiles on Fedora and macOS

Run `python3 scripts/rd-agents install` with Python 3.9+ from a stable checkout on each machine. Add `~/.local/bin` to PATH. The installer links the executable and preserves an existing global file byte for byte. It snapshots existing instructions privately under `${XDG_CONFIG_HOME:-~/.config}/rd-agents/profiles/current/AGENTS.md`. A private profile takes precedence over the repository version. Review private files for secrets and obsolete OS assumptions before sharing any changes through Git.

```sh
rd-agents doctor
rd-agents list
rd-agents status
rd-agents diff current ecc
rd-agents use ecc --dry-run
rd-agents use ecc
rd-agents rollback --dry-run
rd-agents rollback
```

The initial snapshot stays active until you select a profile. `use current` composes common guidance, the private snapshot or portable current policy, detected platform and optional `local.md` in the config directory. `legacy` captures the original repository AGENTS.md. Check its scope before use. `strict` adds explicit quality gates. `minimal` suits small changes. `ecc` is an independent adaptation of [ECC](https://github.com/affaan-m/ECC/blob/main/AGENTS.md) with no plugins required.

Local edits and symlinks block switching. Save edits separately and reconcile them with the private profile before restoring the expected active bytes. Backups and selection history live in `${XDG_STATE_HOME:-~/.local/state}/rd-agents`. Rollback restores exact bytes. Reapply a profile to pick up new platform or local guidance.

## Delivery

In [Magpie Library](https://usemagpie.ai/docs/library) assign the file-backed `~/.agents/AGENTS.md` to the intended clients. Inspect all enabled Library items before `rd-agents sync` because this runs `magpie library sync` across configured items. Use `rd-agents verify` to check for literal content at standard paths. Inspect client overrides and start fresh sessions to confirm effective policy. Repeat sync after a rollback if previously distributed. Keep hooks and permissions client-owned.

## Tests

Run `python3 -I tests/test_profiles.py` on each platform. Tests isolate home directories and simulate platform selection. Verify native package manager discovery with `rd-agents doctor`.
