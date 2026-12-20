---
name: rd-sudo
description: Use when a user-authorized task on their local Linux or macOS computer needs sudo or administrator privileges and the user can authenticate at the desktop.
---

# Local administrator commands

Use this skill from a shell on the target computer. The user's request establishes which operation is authorized. The operating system authenticates it.

## Run an authorized command

1. Identify the exact executable and arguments that need administrator privileges. Tell the user what will run as root. If prompted, they authenticate in the desktop dialog, outside chat and shell-tool input.
2. From the directory containing this `SKILL.md`, invoke the [runner](scripts/run-local-sudo.sh) with Bash. If your shell tool starts elsewhere, pass the absolute path to the runner. Replace the example executable and arguments with the operation the user requested.

   ```bash
   bash scripts/run-local-sudo.sh -- /usr/bin/id -u
   ```

   Pass the program and its arguments directly. On Linux the runner calls `sudo -A -k` with a system askpass helper. On macOS it uses the native administrator prompt through AppleScript from a graphical login session. The macOS path is for commands that take input as arguments and report results as text on stdout. `bash scripts/run-local-sudo.sh --check` checks prerequisites without testing whether the prompt can open.
3. Keep the command in a waitable shell session while the user responds. Check its exit status and diagnostic, then verify the requested outcome. On macOS, `osascript` reports the privileged command's failure in its diagnostic. If the prompt is dismissed or authentication fails, report the outcome and wait for the user to request another attempt. If the command failed after authentication, inspect the resulting state before retrying.

## When the runner is unavailable

- On Linux, `NoNewPrivs=1` blocks sudo in the current process. The user can run the exact command in a normal local terminal or resume in a shell where `NoNewPrivs` is `0`.
- If the desktop path is unavailable, give the user the exact command to run on the target computer. On macOS, use the same handoff for commands that need standard input, separate output streams, an exact numeric exit status, or sudo-specific policy. Use the visible terminal for sudo only when the user can type directly into its password prompt.
- Respect the agent's active tool permissions and the host's account and authorization policies.
