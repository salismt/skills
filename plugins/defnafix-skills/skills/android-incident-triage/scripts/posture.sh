# Read-only network/protection posture. Run on the device:  adb shell sh -s < posture.sh
echo "== always-on VPN: app=$(settings get secure always_on_vpn_app) lockdown=$(settings get secure always_on_vpn_lockdown)"
echo "== VPN / tun interfaces"; ip link 2>/dev/null | grep -iE 'tun|ppp' || echo "none"
dumpsys connectivity | grep -iE 'transports: VPN|VPN CONNECTED' | head -3
for p in $(pm list packages -3 | cut -d: -f2); do appops get "$p" ACTIVATE_VPN 2>/dev/null | grep -q allow && echo "VPN consent: $p"; done
echo "== Play Protect / verifier: enable=$(settings get global package_verifier_enable) adb_installs=$(settings get global verifier_verify_adb_installs) consent=$(settings get global package_verifier_user_consent)"
echo "== Private DNS: mode=$(settings get global private_dns_mode) host=$(settings get global private_dns_specifier)"
echo "== Global HTTP proxy: $(settings get global http_proxy)"
echo "== User CA certs"; ls /data/misc/user/0/cacerts-added 2>&1 | head
echo "== Apps allowed to install unknown apps"
for p in $(pm list packages | cut -d: -f2); do appops get "$p" REQUEST_INSTALL_PACKAGES 2>/dev/null | grep -q '^REQUEST_INSTALL_PACKAGES: allow' && echo "  $p"; done
echo "== Security patch: $(getprop ro.build.version.security_patch)  model: $(getprop ro.product.model)  android: $(getprop ro.build.version.release)"
