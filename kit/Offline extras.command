#!/bin/zsh -f
set -eu
umask 077
cd "${0:A:h}/Extras"
print '1   Translate a sentence'
print '2   Read a photo or scanned page (OCR)'
print '3   Make a picture (SDXL Turbo)'
print '4   Browse a map'
print '5   Look up a book'
print '6   Browse coding manuals in Kiwix'
print '7   Check downloaded files'
print '8   Set up offline software on this Mac'
read 'choice?Type a number and press Return > '
case "$choice" in
4) exec /bin/zsh -f maps.zsh;;
6) open ../Code; print 'Open a .zim file with Kiwix.'; exit;;
7) cd ..; exec shasum -a 256 -c SHA256SUMS;;
1|2|3|5|8) ;;
*) exit;;
esac
if [[ "$choice" == 5 ]]; then exec python3 -I -B books.py; fi
py=/Library/Frameworks/Python.framework/Versions/3.12/bin/python3
if [[ ! -x "$py" ]]; then
 print 'Install Python from Extras > Recovery > python-3.12.10-macos11.pkg, then open this shortcut again.'
 exit 1
fi

dir="$HOME/Library/Application Support/Humanity Offline Tools/2026-12-arm64"
if [[ ! -f "$dir/ready" || ! -x "$dir/bin/python" ]]; then
 print 'First use creates a private software folder on this Mac. Allow about 3 GB.'
 if [[ "$choice" != 8 ]]; then
  read 'go?Set it up now from this drive? Type yes to continue > '
  [[ "$go" == yes ]] || exit
 fi
 mkdir -p "$dir"
 (cd Recovery/Wheels && shasum -a 256 -c ../Wheels.sha256 >/dev/null) || { print 'Software files did not pass verification.'; exit 1; }
 "$py" -I -m venv "$dir"
 "$dir/bin/python" -I -m pip --isolated install --disable-pip-version-check --no-index --no-cache-dir --find-links "$PWD/Recovery/Wheels" -r Recovery/requirements.txt
 "$dir/bin/python" -I -m pip check
 touch "$dir/ready"
fi
py="$dir/bin/python"
case "$choice" in
8) print 'Setup complete. Open this shortcut again and choose a tool.'; exit;;
1) exec "$py" -I -B apps.py Translate;;
2) file=$(osascript -e 'POSIX path of (choose file with prompt "Choose a PNG or JPEG with text")') || exit;;
3) print 'Image generation is experimental. It can slow down a 16 GB Mac. Close other AI tools first.'
   read 'answer?Type YES to load SDXL Turbo > '
   [[ "$answer" == YES ]] || exit 0;;
esac
out=$(osascript -e 'POSIX path of (choose folder with prompt "Choose a local folder for the result")') || exit
dest=$(mktemp -d "$out/Local-XXXXXX")
if [[ "$choice" == 2 ]]; then
 "$py" -I -B apps.py OCR "$file" "$dest"
else
 "$py" -I -B apps.py Picture "$dest"
fi
open "$dest"
