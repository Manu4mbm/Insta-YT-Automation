#!/usr/bin/env bash
# @aiwithdevansh reel render:  bash tools/render.sh specs/<slug>.json
# Output: out/<slug>.mp4 (1080x1920, 30 fps, H.264 + AAC) and out/<slug>-cover.jpg
set -euo pipefail
SPEC="$1"; SLUG=$(basename "$SPEC" .json); mkdir -p out
PROPS="out/.props-$SLUG.json"; python3 -c "import json,sys; json.dump({'spec': json.load(open(sys.argv[1]))}, open(sys.argv[2],'w'), ensure_ascii=False)" "$SPEC" "$PROPS"
npx remotion render src/index.ts ${COMP:-Reel} "out/$SLUG.mp4" --props="$PROPS" --concurrency=${CONC:-2} --gl=swangle --log=error --codec=h264
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of default=nw=1 "out/$SLUG.mp4"
