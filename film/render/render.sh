#!/bin/bash
# 横竖版各自构图，两个场景直接拼接未压缩帧，仅编码一次。
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
model="${QH_MODEL:-$src/../../miniature/Qinghe_Motion.blend}"
blender="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
py="${PYTHON:-python3}"
mode="${1:-wide}"
case "$mode" in
  wide|vertical|both|prepare) ;;
  *) echo "用法: bash render.sh [wide|vertical|both|prepare] [preview|1080p|4K] [full|action]" >&2; exit 2 ;;
esac
case "${2:-preview}" in
  preview) long=640; short=360; aa=1; exposure=single ;;
  1080p) long=1920; short=1080; aa=4; exposure=shutter ;;
  4K) long=3840; short=2160; aa=4; exposure=shutter ;;
  *) echo '分辨率可选 preview、1080p、4K' >&2; exit 2 ;;
esac
case "${3:-full}" in
  full) first=0; count=705 ;;
  action) first=330; count=375 ;;
  *) echo '剪辑可选 full 或 action' >&2; exit 2 ;;
esac
export PYTHONDONTWRITEBYTECODE=1
mkdir -p .build
cd .build
if [[ "${QH_REUSE:-0}" != 1 ]]; then
  [[ -f "$model" ]] || { echo "找不到模型 $model" >&2; exit 2; }
  "$py" "$src/titles.py"
  "$blender" -b --factory-startup --disable-autoexec "$model" --python-exit-code 1 -P "$src/export.py"
  for data in edges opening press target fracture rhythm; do
    "$py" "$src/$data.py"
  done
  clang++ -O3 -std=c++17 -fobjc-arc -framework Foundation -framework Metal "$src/engine.mm" -o engine
fi
cp "$src/intro.metal" "$src/action.metal" .
[[ "$mode" != prepare ]] || exit 0

encode() {
  local width=$1 size=$2 out=$3
  {
    ./engine intro "$width" "$aa" "$first" 345 "$exposure" &&
    ./engine action "$width" "$aa" 15 375 "$exposure"
  } | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgba -video_size "$size" -framerate 30 -i pipe:0 \
    -an -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' \
    -c:v libx264 -threads 10 -preset fast -crf 15.8 -profile:v high -level:v 5.1 -maxrate 86M -bufsize 100M \
    -g 60 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart "$out.part.mp4"
  frames=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$out.part.mp4")
  [[ "$frames" == "$count" ]] || { echo "帧数异常 $frames / $count" >&2; exit 1; }
  mv "$out.part.mp4" "$out.mp4"
  echo "$PWD/$out.mp4"
}
suffix="${2:-preview}_${3:-full}"
if [[ "$mode" != vertical ]]; then encode "$long" "${long}x${short}" "wide_$suffix"; fi
if [[ "$mode" != wide ]]; then encode "-$short" "${short}x${long}" "vertical_$suffix"; fi
