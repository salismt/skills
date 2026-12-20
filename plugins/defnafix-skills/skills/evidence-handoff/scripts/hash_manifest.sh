#!/bin/sh
# Make every file in a directory read-only and write SHA256SUMS.txt with a UTC timestamp and source note.
# usage: hash_manifest.sh <evidence-dir> "<where the files came from>"
set -eu
D="$1"; NOTE="${2:-unspecified source}"
cd "$D"
rm -f SHA256SUMS.txt
{
  echo "# SHA-256 manifest recorded $(date -u +%FT%TZ)"
  echo "# source: $NOTE"
  find . -maxdepth 1 -type f ! -name SHA256SUMS.txt -print0 | sort -z | xargs -0 shasum -a 256
} > SHA256SUMS.txt
find . -maxdepth 1 -type f -exec chmod 444 {} +
cat SHA256SUMS.txt
echo "verify later with: (cd \"$D\" && shasum -a 256 -c SHA256SUMS.txt)"
