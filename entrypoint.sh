#!/bin/sh
set -e

primary_dir="$HOME/.low-vi-bot"
legacy_dir="$HOME/.vi-nano-bot"

has_state() {
    [ -f "$1/config.json" ] || [ -d "$1/workspace" ] || [ -d "$1/sessions" ] || [ -d "$1/history" ] || [ -d "$1/memory" ] || [ -d "$1/media" ]
}

dir="$primary_dir"
if ! has_state "$primary_dir" && has_state "$legacy_dir"; then
    dir="$legacy_dir"
fi

if [ -d "$dir" ] && [ ! -w "$dir" ]; then
    owner_uid=$(stat -c %u "$dir" 2>/dev/null || stat -f %u "$dir" 2>/dev/null)
    cat >&2 <<EOF
Error: $dir is not writable (owned by UID $owner_uid, running as UID $(id -u)).

Fix (pick one):
  Host:   sudo chown -R 1000:1000 ~/.low-vi-bot
  Host:   sudo chown -R 1000:1000 ~/.vi-nano-bot
  Docker: docker run --user \$(id -u):\$(id -g) ...
  Podman: podman run --userns=keep-id ...
EOF
    exit 1
fi

exec low-vi-bot "$@"
