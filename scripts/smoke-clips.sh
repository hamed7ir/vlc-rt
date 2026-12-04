#!/bin/sh
# vlc-rt: server smoke test of a build with a clip folder (x86 build, run here; dummy audio/video outputs, so no
# window and no sound on his desktop; the subtitle renderer still runs: the spu core renders text before display).
#   sh /f/vlc-rt/scripts/smoke-clips.sh <bin dir with vlc.exe + libvlc.dll + lua\> <clips dir> <out dir (new)>
# one log per clip (debug level), then a table: which demux, decoders, text renderer each clip used, and its errors.
BIN=${1:?bin dir}; CLIPS=${2:?clips dir}; OUT=${3:?out dir}
[ -e "$OUT" ] && { echo "$OUT exists"; exit 1; }
mkdir -p "$OUT" || exit 1
KR=/f/vlc-rt/kit-src/kitrun/x86/kitrun.exe
WOUT=$(cygpath -m "$OUT" 2>/dev/null || echo "$OUT")
export PWD
for f in "$CLIPS"/*; do
  case "$f" in *.srt|*README*) continue ;; esac
  n=$(basename "$f"); b=${n%.*}
  "$KR" 120 "$BIN/vlc.exe" -I dummy --dummy-quiet -V dummy -A dummy --play-and-exit --no-video-title-show \
    --ignore-config --verbose=0 --log-verbose=2 --file-logging "--logfile=$WOUT/$b.txt" "$(cygpath -w "$f")" \
    > "$OUT/$b.run.txt" 2>&1
  echo "$n: $(grep -h "kitrun:" "$OUT/$b.run.txt" | tail -1)"
done
# lua: dumpmeta prints the tags of the mp3 and quits
mp3=$(ls "$CLIPS"/*.mp3 2>/dev/null | head -1)
if [ -n "$mp3" ]; then
  "$KR" 60 "$BIN/vlc.exe" -I luaintf --lua-intf dumpmeta -V dummy -A dummy --no-video-title-show --ignore-config \
    --verbose=2 --log-verbose=2 --file-logging "--logfile=$WOUT/lua-dumpmeta.txt" "$(cygpath -w "$mp3")" \
    > "$OUT/lua-dumpmeta.run.txt" 2>&1
  echo "lua dumpmeta: $(grep -h "kitrun:" "$OUT/lua-dumpmeta.run.txt" | tail -1)"
fi
echo
echo "== modules per clip"
for l in "$OUT"/*.txt; do
  case "$l" in *.run.txt) continue ;; esac
  b=$(basename "$l" .txt)
  m=$(grep -ohE 'using (demux|audio decoder|video decoder|decoder|text renderer|spu decoder|stream filter|stream_directory|access|packetizer) module "[^"]+"' "$l" \
      | sed -E 's/using ([a-z_ ]+) module "([^"]+)"/\1=\2/' | sort -u | tr '\n' ' ')
  e=$(grep -cE " (error|warning): " "$l")
  printf '%s\n   %s\n   errors+warnings: %s\n' "$b" "$m" "$e"
done
echo
echo "== error lines (first 3 per clip)"
for l in "$OUT"/*.txt; do
  case "$l" in *.run.txt) continue ;; esac
  g=$(grep -hE " error: " "$l" | head -3)
  [ -n "$g" ] && printf '%s:\n%s\n' "$(basename "$l" .txt)" "$g"
done
