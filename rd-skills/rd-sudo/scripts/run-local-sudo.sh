#!/usr/bin/env bash

fail() {
    printf 'rd-sudo: %s\n' "$1" >&2
    exit 1
}

check_only=false
if [[ $# -eq 1 && $1 == --check ]]; then
    check_only=true
else
    if [[ $# -lt 2 || $1 != -- || $2 != /* ]]; then
        printf 'Usage: bash run-local-sudo.sh --check | -- /absolute/executable [argument ...]\n' >&2
        exit 64
    fi
    shift
fi

run_linux() {
    if ! $check_only; then
        [[ -f $1 && -x $1 ]] || fail "Executable not found or not executable: $1"
    fi
    [[ -r /proc/self/status ]] || fail 'Linux process status is unavailable.'
    while read -r field value _; do
        if [[ $field == NoNewPrivs: ]]; then
            [[ $value != 1 ]] || fail 'NoNewPrivs=1 blocks sudo in this command environment.'
            break
        fi
    done </proc/self/status

    [[ -x /usr/bin/sudo ]] || fail 'System sudo was not found at /usr/bin/sudo.'
    [[ -n ${DISPLAY:-} || -n ${WAYLAND_DISPLAY:-} ]] || fail 'A desktop session is unavailable.'

    for helper in /usr/libexec/openssh/gnome-ssh-askpass /usr/lib/openssh/gnome-ssh-askpass /usr/bin/ssh-askpass; do
        [[ -f $helper && -x $helper ]] || continue
        if $check_only; then
            printf 'Desktop sudo prerequisites present (helper %s).\n' "$helper"
            exit 0
        fi

        export SUDO_ASKPASS="$helper"
        exec /usr/bin/sudo -A -k -p "Local agent requests sudo for ${1##*/}. Password for %p: " -- "$@"
    done

    fail 'No supported system askpass helper is installed.'
}

run_macos() {
    [[ -x /usr/bin/osascript ]] || fail 'System osascript is unavailable.'
    /bin/launchctl print "gui/$UID" >/dev/null 2>&1 || fail 'A macOS GUI session is unavailable for this account.'
    if $check_only; then
        printf 'macOS administrator prompt prerequisites present (osascript and a GUI session).\n'
        exit 0
    fi

    exec /usr/bin/osascript - "$PWD" "$@" <<'APPLESCRIPT'
on run argv
    set workingDirectory to item 1 of argv
    set commandText to "cd " & quoted form of workingDirectory & " && exec"
    repeat with argumentText in (items 2 thru -1 of argv)
        set commandText to commandText & " " & quoted form of (contents of argumentText)
    end repeat
    do shell script commandText with administrator privileges without altering line endings
end run
APPLESCRIPT
}

case $(/usr/bin/uname -s) in
    Linux) run_linux "$@" ;;
    Darwin) run_macos "$@" ;;
    *) fail 'The runner supports Linux and macOS.' ;;
esac
