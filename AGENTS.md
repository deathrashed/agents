Before starting any task, read ~/.agents/main.md in full and follow its instructions.
## Maintaining rd-agents

Global defaults live under `profiles/`. Keep machine-specific guidance in `platforms/` and private snapshots outside Git. Run `python3 -I tests/test_profiles.py` and `python3 -I tests/test_delivery.py` before delivery. Keep client templates aligned with [specialist roles](docs/portable-agents.md). Avoid running legacy installers during profile work.

