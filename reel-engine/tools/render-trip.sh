#!/usr/bin/env bash
# Render a Trip (itinerary) reel:  bash tools/render-trip.sh specs/trip-<slug>.json
# Music = spec.music (file in public/), ducked under the voice with sidechain compression.
set -euo pipefail
SPEC="$1"; SLUG=$(basename "$SPEC" .json); SLUG=${SLUG#trip-}; mkdir -p out
MUSIC=public/$(python3 -c "import json;print(json.load(open('$SPEC'))['music'])")
npx remotion render src/index.ts Trip "out/$SLUG-raw.mp4" --props="$SPEC" --concurrency=2 --log=error
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/$SLUG-raw.mp4")
ENC="-c:v libx264 -crf 20 -preset medium -maxrate 9M -bufsize 18M -pix_fmt yuv420p -profile:v high -level 4.1 -r 30 -g 60 -movflags +faststart"
ffmpeg -v error -y -i "out/$SLUG-raw.mp4" -i "$MUSIC" -filter_complex "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][sc];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:$D,afade=t=in:d=0.8,afade=t=out:st=$(python3 -c "print($D-1.3)"):d=1.3,volume=${MUSIC_VOL:-0.32}[m];[m][sc]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=400[md];[vo][md]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" $ENC -c:a aac -b:a 192k -ar 48000 -ac 2 "out/$SLUG.mp4"
echo "done: out/$SLUG.mp4 ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "out/$SLUG.mp4") s)"
