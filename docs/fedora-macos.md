# Fedora and macOS installation

Use a stable checkout and Python 3.9 or newer. On mutable Fedora inspect `rpm -q python3 git` and use `sudo dnf install python3 git` only for approved missing dependencies. On Atomic Fedora inspect `rpm-ostree status` or `bootc status` before changing the host. Run the manager where the clients run. A Toolbx environment can report a different OS from its host.

On macOS check `uname -m`, `command -v python3` and `brew --prefix` if Homebrew is installed. Use `brew install python` when required and authorized. Keep shell configuration local. Add `export PATH="$HOME/.local/bin:$PATH"` to the appropriate shell startup file if needed.

Run `sh scripts/install-profiles.sh`, then `rd-agents doctor` and `rd-agents status`. Compare `rd-agents use current --dry-run` with the live file before activating. Follow [profile management](profiles.md) for rollback and delivery. On a second computer use the same checkout revision and repeat the installation. Existing private snapshots are machine-specific.
