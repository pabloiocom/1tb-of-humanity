#!/bin/zsh -f
set -eu
umask 077
root="${0:A:h}"
tools="$root/Tools/Speech"
fail() { print -ru2 -- "$1"; exit 1; }
[[ $(uname -m) == arm64 ]] || fail 'Use an Apple Silicon Mac for this shortcut.'
audio=${1:-}
if [[ -z "$audio" ]]; then
 audio=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "Choose a local audio recording, such as a Voice Memo")') || exit 0
fi
[[ -f "$audio" ]] || fail 'Choose a recording saved on this computer.'
quality=${2:-}
if [[ -z "$quality" ]]; then
 quality=$(/usr/bin/osascript -e 'button returned of (display dialog "Quick is best for a first try. Detailed uses Whisper large-v3 and takes longer." buttons {"Cancel","Detailed","Quick"} default button "Quick")') || exit 0
fi
case "$quality" in
 Quick) model="$tools/ggml-base.bin";;
 Detailed) model="$root/Models/ggerganov/whisper.cpp/ggml-large-v3.bin";;
 *) fail 'Choose Quick or Detailed.';;
esac
[[ -r "$model" && -x "$tools/whisper-cli" ]] || fail 'Missing speech files. Keep the original folder layout.'
out=${3:-}
if [[ -z "$out" ]]; then
 out=$(/usr/bin/osascript -e 'POSIX path of (choose folder with prompt "Where should the transcript go? Choose a local folder for private audio.")') || exit 0
fi
[[ -d "$out" ]] || fail 'Choose a folder for the result.'
work=$(mktemp -d "${TMPDIR:-/tmp}/localvoice.XXXXXXXX")
trap 'rm -f -- "$work/input.wav"; rmdir "$work" || true' EXIT
print 'Preparing audio on this Mac…'
/usr/bin/afconvert -f WAVE -d LEI16@16000 -c 1 "$audio" "$work/input.wav" || fail 'Cannot convert audio. Try an unprotected WAV or M4A recording.'
dest=$(mktemp -d "$out/Transcript-$(date +%Y%m%d-%H%M%S)-XXXXXX") || fail 'Choose a writable folder.'
print -r -- "Writing text and subtitles in $dest"
"$tools/whisper-cli" -m "$model" -f "$work/input.wav" -l auto -otxt -osrt -of "$dest/Recording" -t 4 || fail 'Transcription stopped. Try Quick with a shorter clip.'
[[ -s "$dest/Recording.txt" ]] || fail 'No speech detected. Listen to the recording and try a clearer section.'
print -r -- "Finished. Check names and numbers against the audio. Folder: $dest"
if (( $# < 3 )); then /usr/bin/open -R "$dest/Recording.txt"; fi
