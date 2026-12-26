#!/usr/bin/env bash
set -euo pipefail

# Only copy resources the browser uses. Start with a fresh staging directory.
mkdir _site
mkdir _site/{output,art,type,audio}
cp index.html guide.js screen.js screen.css sun.svg _site/
cp -r thumb _site/
cp art/*.png _site/art/
cp type/24.png _site/type/
cp audio/score.wav _site/audio/
unzip -q output/NANCHANG_SUN_UHD.zip 'UHD/*.png' -d _site/
for i in {01..24}; do test -s "_site/UHD/$i.png"; done

# Preserve master downloads and the offline player. Use same-origin, seekable
# streams for playback so the browser never depends on a signed release URL.
project=https://github.com/mangooding/NANCHANG_SUN
sed -i \
  -e "s|href=\"output/|href=\"$project/releases/download/v1.0.0/|g" \
  -e "s|href=\"README.md\"|href=\"$project#readme\"|" \
  _site/index.html

# A smaller cover is enough for first paint. Keep the PNG for the catalogue.
ffmpeg -nostdin -loglevel error -i art/teng.png -frames:v 1 -q:v 2 _site/cover.jpg
sed -i 's|art/teng.png|cover.jpg|g' _site/index.html _site/screen.css

encode() {
  local name="NANCHANG_SUN_$1.mp4"
  local out="_site/output/$name"
  ffmpeg -nostdin -hide_banner -loglevel error -i "output/$name" \
    -map 0:v:0 -map 0:a:0 -c:v libx264 -preset veryfast -crf 21 \
    -maxrate "$2" -bufsize "$3" -g 48 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:a copy -movflags +faststart "$out"
  local stream
  stream=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$out")
  test "$stream" = "$4,1728"
  du -h "$out"
}
encode HD 4800k 7200k 1920,1080
encode 4K 9800k 14700k 3840,2160
