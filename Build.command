#!/bin/zsh -f
set -eu
cd "${0:A:h}"
if ! command -v python3 >/dev/null || ! python3 -I -c 'import sys; sys.exit(sys.version_info < (3,11))'; then
  echo 'Install Python 3.11 or newer from python.org, then reopen Build.command.'
  exit 1
fi
target=$(osascript -e 'POSIX path of (choose folder with prompt "Choose a drive or folder. Files go in a new Humanity folder.")') || exit 0
exec /usr/bin/caffeinate -i python3 -I build.py "$target" --menu
