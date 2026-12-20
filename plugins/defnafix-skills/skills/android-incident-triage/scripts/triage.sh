# Read-only Android triage. Run on the device:  adb shell sh -s < triage.sh
# Prints apps sorted by install time with installer, plus the abuse-prone settings.
echo "=== ACCESSIBILITY (enabled=$(settings get secure accessibility_enabled))"; settings get secure enabled_accessibility_services
echo "=== NOTIFICATION LISTENERS"; settings get secure enabled_notification_listeners
echo "=== DEFAULT SMS"; settings get secure sms_default_application
echo "=== DEVICE ADMINS"; dumpsys device_policy | grep -E 'admin=|ComponentInfo' | sort -u
echo "=== ACTIVE SCREEN CAPTURE"; dumpsys media_projection | grep -iE 'package|projection|uid' | head
echo "=== THIRD-PARTY APPS: installer | firstInstall | package   (newest first)"
for p in $(pm list packages -3 | cut -d: -f2); do
  d=$(dumpsys package "$p")
  inst=$(echo "$d" | grep -m1 'installerPackageName=' | sed 's/.*installerPackageName=//')
  ft=$(echo "$d" | grep -m1 'firstInstallTime=' | sed 's/.*firstInstallTime=//')
  echo "$inst | $ft | $p"
done | sort -t'|' -k2 -r
echo "=== RECENT APKs IN DOWNLOAD (last 14 days)"; find /sdcard/Download -maxdepth 2 -iname '*.apk' -mtime -14 2>/dev/null
echo "=== TOP CPU"; top -b -n 1 -o PID,USER,%CPU,%MEM,NAME -s 3 | head -15
