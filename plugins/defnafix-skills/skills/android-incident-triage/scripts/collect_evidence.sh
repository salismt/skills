#!/bin/sh
# Collect read-only text evidence about one suspect package into a file (run on the Mac; needs adb, sandbox off).
# usage: collect_evidence.sh <package> <outfile>
set -eu
P="$1"; OUT="$2"
{
  echo "# Evidence: $P  collected $(date -u +%FT%TZ) via adb from $(adb shell getprop ro.product.model) serial $(adb get-serialno)"
  echo "## pm path"; adb shell pm path "$P"
  echo "## sha256 + size (computed on device)"; adb shell "for f in \$(pm path $P | cut -d: -f2); do sha256sum \$f; ls -l \$f; done"
  echo "## dumpsys package"; adb shell dumpsys package "$P"
  echo "## appops (relative times are measured from the collection time in the header)"; adb shell appops get "$P"
  echo "## running processes"; adb shell "ps -A -o PID,USER,%CPU,RSS,NAME | grep -i '$P' || true"
  echo "## running services"; adb shell dumpsys activity services "$P"
  echo "## accessibility"; adb shell "settings get secure enabled_accessibility_services; dumpsys accessibility | grep -i '$P' || true"
} > "$OUT" 2>&1
chmod 444 "$OUT"
shasum -a 256 "$OUT"
