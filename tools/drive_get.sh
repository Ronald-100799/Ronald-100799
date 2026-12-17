#!/usr/bin/env bash
# Download Ron's shared Google Drive files (works for "anyone with the link" files; no connector needed).
#   tools/drive_get.sh FILE_ID OUT.mp4          # one file (ID from .../file/d/<ID>/view)
#   tools/drive_get.sh --list FOLDER_ID         # list a shared folder: <file id> <name>
set -euo pipefail
if [ "${1:-}" = "--list" ]; then
  curl -sSL "https://drive.google.com/embeddedfolderview?id=$2" | grep -oE 'file/d/[A-Za-z0-9_-]+|flip-entry-title">[^<]+' \
    | sed -e 's#file/d/##' -e 's#flip-entry-title">##' | paste - -
else
  curl -sSL -o "$2" "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t" -w "%{http_code} %{size_download} bytes\n"
fi
