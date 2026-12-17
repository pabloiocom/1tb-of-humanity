#!/bin/zsh -f
set -eu
cd "${0:A:h}/Maps"
maps=(*.map(N))
(( ${#maps} )) || { print 'Maps are still downloading.'; exit 1; }
print 'Select a country by number. Drag to move and use + or - to zoom.'
select file in "${maps[@]}"; do [[ -n "$file" ]] && break; done
home="$HOME/Library/Application Support/Humanity Offline Tools/Map Java 21"
if [[ ! -x "$home/Contents/Home/bin/java" ]]; then
 print 'Preparing the offline map viewer on this Mac…'
 mkdir -p "${home:h}"
 temp=$(mktemp -d "${home:h}/Map-XXXXXX")
 (cd Viewer && shasum -a 256 -c Java.sha256) || exit 1
 tar xf Viewer/java.tar.gz -C "$temp" --strip-components=1
 mv "$temp" "$home"
fi
exec "$home/Contents/Home/bin/java" -Xmx1g -cp "Viewer/*" Viewer/Atlas.java "$file"
