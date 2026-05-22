#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

AUDIO_FILE="${1:-voiceover_draft.ogg}"
VIDEO_FILE="${2:-final.mp4}"
OUTPUT_FILE="${3:-final_voiced.mp4}"

if [[ ! -f "$VIDEO_FILE" ]]; then
  echo "Video file not found: $VIDEO_FILE" >&2
  echo "Available candidates:" >&2
  ls -1 final*.mp4 2>/dev/null || true
  exit 1
fi

if [[ ! -f "$AUDIO_FILE" ]]; then
  echo "Audio file not found: $AUDIO_FILE" >&2
  echo "Available candidates:" >&2
  ls -1 voiceover_draft.* 2>/dev/null || true
  exit 1
fi

ffmpeg -y \
  -i "$VIDEO_FILE" \
  -i "$AUDIO_FILE" \
  -c:v copy \
  -c:a aac \
  -shortest \
  "$OUTPUT_FILE"
