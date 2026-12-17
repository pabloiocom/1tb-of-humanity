#!/bin/zsh -f
set -eu
umask 077
file=${1:-}
if [[ -z "$file" ]]; then
 file=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "Choose a plain text (.txt) file to read aloud")') || exit 0
fi
[[ -f "$file" && "${file:e:l}" == txt ]] || { print 'Choose a plain .txt file, such as Recording.txt.'; exit 1; }
if [[ $# -ge 2 ]]; then
 mode=Save
 out="$2"
else
 mode=$(/usr/bin/osascript -e 'button returned of (display dialog "Use the voice installed on this Mac. Control-C stops playback." buttons {"Cancel","Save","Listen"} default button "Listen")') || exit 0
 if [[ "$mode" == Save ]]; then
  out=$(/usr/bin/osascript -e 'POSIX path of (choose folder with prompt "Save a spoken audio copy in this folder")') || exit 0
 fi
fi
if [[ "$mode" == Save ]]; then
 dest=$(mktemp -d "$out/Spoken-XXXXXX")
 /usr/bin/say -f "$file" -o "$dest/Reading.aiff"
 print -r -- "Saved $dest/Reading.aiff"
 if (( $# < 2 )); then /usr/bin/open -R "$dest/Reading.aiff"; fi
else
 /usr/bin/say -f "$file"
fi
