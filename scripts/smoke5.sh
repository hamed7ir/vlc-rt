#!/bin/sh
# vlc-rt: kit 5 server checks on the x86 build (dummy audio/video outputs: no window, no sound on his desktop).
#   sh /f/vlc-rt/scripts/smoke5.sh <bin dir: vlc.exe libvlc.dll lua\ hrtfs\ locale\> <clips5 dir> <out dir (new)>
# what the kit's run-auto.cmd runs (aac default and through faad, vp9 through libvpx, 5.1 ac3 to headphones through
# spatialaudio, chromaprint, x264/x265 encodes played back, https through gnutls), then the translations
# (--language=de) and the kit 5 modules in --list. one log each in <out>, then a table like smoke-clips.sh.
# input paths in backslash form: vlc drops "F:/x" arguments (vlc_path2uri wants a backslash after the drive).
BIN=${1:?bin dir}; CLIPS=${2:?clips dir}; OUT=${3:?out dir}
[ -e "$OUT" ] && { echo "$OUT exists"; exit 1; }
mkdir -p "$OUT" || exit 1
KR=/f/vlc-rt/kit-src/kitrun/x86/kitrun.exe
W=$(cygpath -m "$OUT")
WB=$(cygpath -w "$OUT")
C=$(cygpath -w "$CLIPS")
export PWD
V="-I dummy --dummy-quiet -V dummy -A dummy --play-and-exit --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging"
run() {  # run <limit s> <name> <input> [vlc options...]
  t=$1; n=$2; in=$3; shift 3
  "$KR" "$t" "$BIN/vlc.exe" $V "--logfile=$W/$n.txt" "$@" "$in" > "$OUT/$n.run.txt" 2>&1
  echo "$n: $(grep -h 'kitrun:' "$OUT/$n.run.txt" | tail -1)"
}
run 240 01-aac "$C\01_h264-aac_mp4.mp4"
run 240 01-aac-faad "$C\01_h264-aac_mp4.mp4" --codec=faad
run 240 02-vpx "$C\02_vp9-opus_mkv-vpx.mkv" --codec=vpx
# binaural 5.1 = stereo mode "headphones" (6; vlc picks it itself for a headphone endpoint). --spatialaudio-headphones
# is only for ambisonic input (12-02 kit 5 lesson)
# --codec=avcodec: the server's dummy audio output accepts s/pdif passthrough (even with --no-spdif), so a52 would
# never be decoded here; on the tablet mmdevice refuses passthrough and avcodec decodes anyway
run 240 03-spatialaudio "$C\03_ac3-51_spatialaudio-headphones.ac3" --codec=avcodec --stereo-mode=6
# chromaprint's stream output needs a data holder from its caller (the fingerprinter): no command-line run, the
# module list below shows it is there
run 120 04-mp3 "$C\04_mp3_chromaprint.mp3"
run 600 05-x264-encode "$C\01_h264-aac_mp4.mp4" --stop-time=5 \
  "--sout=#transcode{vcodec=h264,venc=x264{preset=ultrafast},vb=400,width=320,height=176,acodec=mp4a,ab=96,channels=2}:std{access=file,mux=mp4,dst='$WB\x264.mp4'}"
run 900 06-x265-encode "$C\01_h264-aac_mp4.mp4" --stop-time=2 \
  "--sout=#transcode{vcodec=hevc,vb=300,width=320,height=176,acodec=mp4a,ab=96,channels=2}:std{access=file,mux=mp4,dst='$WB\x265.mp4'}"
if [ -f "$OUT/x264.mp4" ]; then run 120 07-x264-play "$WB\x264.mp4"; else echo "x264.mp4 was not written"; fi
if [ -f "$OUT/x265.mp4" ]; then run 120 08-x265-play "$WB\x265.mp4"; else echo "x265.mp4 was not written"; fi
run 120 09-https "https://streams.videolan.org/samples/MPEG-4/test_qcif_200_aac_64.mp4"
# translations: winvlc.c takes "--language de" (two arguments; "--language=de" is dropped) and puts LANG=de in
# the environment. vlc logs "translation test: code is ..." (_("C") = the catalog's language code)
"$KR" 60 "$BIN/vlc.exe" --language de -I dummy --dummy-quiet --ignore-config --log-verbose=2 --file-logging \
  "--logfile=$W/lang-de.txt" vlc://quit > "$OUT/lang-de.run.txt" 2>&1
echo "lang de: $(grep -h 'translation test' "$OUT/lang-de.txt" | sed 's/^.*translation test/translation test/')"
"$KR" 120 "$BIN/vlc.exe" --ignore-config --list > "$OUT/list-en.run.txt" 2>&1
"$KR" 120 "$BIN/vlc.exe" --language de --ignore-config --list > "$OUT/list-de.run.txt" 2>&1
echo "list en/de: $(wc -l < "$OUT/list-en.run.txt") / $(wc -l < "$OUT/list-de.run.txt") lines," \
  "$(diff "$OUT/list-en.run.txt" "$OUT/list-de.run.txt" | grep -c '^>') lines differ"
echo "german sample: $(grep -m3 -iE 'Dekoder|Ausgabe|Wiedergabe' "$OUT/list-de.run.txt" | tr -s ' ' | tr '\n' '|')"
echo
echo "== kit 5 modules in --list"
for m in faad vpx aom x264 x26410b x265 zvbi aribsub aribcam spatialaudio stream_out_chromaprint dcp live555 upnp \
         microdns nfs smb sftp access_srt access_output_srt rist access_output_rist access_output_shout vnc gnutls \
         stream_out_chromecast demux_chromecast remoteosd access_output_livehttp; do
  grep -qE "^ +$m( |$)" "$OUT/list-en.run.txt" && printf '%s ok, ' "$m" || printf '%s MISSING, ' "$m"
done
echo
echo
echo "== modules per run"
for l in "$OUT"/*.txt; do
  case "$l" in *.run.txt) continue ;; esac
  b=$(basename "$l" .txt)
  m=$(grep -ohE 'using (demux|audio decoder|video decoder|decoder|encoder|text renderer|spu decoder|stream filter|stream_directory|access|packetizer|sout stream|sout access|sout mux|audio filter|audio renderer|tls client) module "[^"]+"' "$l" \
      | sed -E 's/using ([a-z_ ]+) module "([^"]+)"/\1=\2/' | sort -u | tr '\n' ' ')
  e=$(grep -cE " (error|warning): " "$l")
  printf '%s\n   %s\n   errors+warnings: %s\n' "$b" "$m" "$e"
done
echo
echo "== binaural (03)"
grep -hiE "spatialaudio|binaural|hrtf|sofa" "$OUT/03-spatialaudio.txt" | head -5
echo
echo "== error lines (first 3 per run)"
for l in "$OUT"/*.txt; do
  case "$l" in *.run.txt) continue ;; esac
  g=$(grep -hE " error: " "$l" | head -3)
  [ -n "$g" ] && printf '%s:\n%s\n' "$(basename "$l" .txt)" "$g"
done
exit 0
