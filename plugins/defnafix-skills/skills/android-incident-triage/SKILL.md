---
name: android-incident-triage
description: Read-only triage and safe clean-up of a possibly compromised Android phone over USB/adb — find sideloaded or malicious apps, check Accessibility / device-admin / VPN / Play Protect abuse, hash the APK on the device, capture evidence, then remove only with the owner's confirmation. Use whenever someone says a phone was "hacked", runs hot or drains after installing something, clicked a fake Play Store / tax / bank / courier link, installed an APK from WhatsApp, or suspects a banking trojan or remote-access app — even if they never mention adb.
---

# Android incident triage

Goal: find what is on the phone, prove it with evidence, and remove it safely, in that order. Removing first destroys evidence the bank and the police will want.

## 0. Before touching the phone

These steps protect money and accounts, so do them first:
- **Accounts:** from a different, clean device, the owner calls their banks and e-wallets (block mobile banking) and changes the Google, email and WhatsApp passwords. In WhatsApp they turn on two-step verification and check Linked devices.
- **Network:** put the phone in **Airplane mode** and turn Wi-Fi off. adb over USB still works, and this cuts the operator's remote control.
- **Mac safety:** USB plus adb lets the Mac control the phone, not the other way round. An APK cannot run on macOS.

## 1. Connect

1. **Install adb.** The user runs `brew install --cask android-platform-tools` (Homebrew writes outside the sandbox).
2. **Enable USB debugging on the phone:** Settings → About phone → Software information → tap **Build number** 7 times, then Developer options → **USB debugging** on. Plug in, unlock, tap **Allow** on the prompt.
3. **Run adb outside the sandbox.** It needs `~/.android`, a local port and USB access, so expect a sandbox failure, then rerun with the sandbox off.
4. **If `adb devices` is empty:**
   - Restart the server: `adb kill-server; adb start-server`.
   - Check the USB interfaces: `ioreg -p IOService -l -w0 -r -n SAMSUNG_Android | grep bInterface`. If you see MTP but no class 255 / subclass 66 interface, USB debugging is effectively off.
   - On Samsung, check **Auto Blocker** (One UI 6+), which blocks USB commands, and that the Developer options master switch is on.
   - If Developer options keeps turning itself off, that is evidence: some trojans watch for it.

## 2. Read-only triage

Run `scripts/triage.sh` on the device. It only reads; it changes nothing.

```bash
adb shell sh -s < scripts/triage.sh
```

It prints:
- third-party apps sorted by `firstInstallTime`, with each app's installer;
- Accessibility services, notification listeners, device admins, media projection;
- the default SMS app and top CPU users.

Then run `scripts/posture.sh`: VPN / always-on VPN, Private DNS, global proxy, Play Protect settings, user CA certificates, and which apps may install unknown apps.

**How to read the results:**
- **Installer `com.google.android.packageinstaller`** with a recent `firstInstallTime` means sideloaded. Line the time up with when the user tapped the link.
- **A random package name** (`com.qwex.plmnb`) next to a familiar app label is a red flag.
- **For the suspect app**, run `dumpsys package <pkg>` and `appops get <pkg>`. `appops` shows what the app was actually *allowed*, with relative times ("+4h41m ago"); the manifest only shows what it asked for.

**The appops entries that matter:**

| Entry | What it means |
|---|---|
| `BIND_ACCESSIBILITY_SERVICE`, `ACCESS_ACCESSIBILITY` | It can read the screen and tap by itself |
| `ACCESS_RESTRICTED_SETTINGS` | Android 13+ sideload bypass of the Accessibility block |
| `SYSTEM_ALERT_WINDOW` | Overlays |
| `PROJECT_MEDIA` | Screen capture |
| `READ_SMS`, `CAMERA`, `RECORD_AUDIO` | Data the app could reach, if `allow` |

- **Running services:** `dumpsys activity services <pkg>` shows names such as `RemoteService` or `ScreenRecordService`.
- **Leftover installers:** look in `/sdcard/Download` for recent `*.apk` files and dropper folders (for example `NetworkStressInstaller/`).

## 3. Evidence before removal

- **Hash on the device:**

  ```bash
  adb shell 'for f in $(pm path <pkg> | cut -d: -f2); do sha256sum $f; ls -l $f; done'
  ```

  This gives an identifier without copying malware to the Mac.
- **Text evidence:** `scripts/collect_evidence.sh <pkg> <outfile>` saves package info, permissions, appops, services, Accessibility state and the hash, with a UTC header. Store it with the case (see the `evidence-handoff` skill).
- **The sample itself** is pulled **by the user**, not by the agent, because copying live malware onto the machine is the user's decision. Give them the commands:

  ```bash
  adb pull <path> name.apk.bin
  shasum -a 256 name.apk.bin
  zip -P infected name.zip name.apk.bin && rm name.apk.bin
  ```

  Check the hash matches the on-device one, and seal the zip **before** deleting anything on the phone.

## 4. Removal (needs explicit confirmation)

State exactly what will be removed. Uninstalling is irreversible, so get a clear yes first. Then:

```bash
adb shell am force-stop <pkg>
adb shell pm uninstall <pkg>          # works even when the phone's UI blocks uninstall, unless it holds device admin
adb shell appops set com.android.chrome REQUEST_INSTALL_PACKAGES deny   # or whichever browser installed it
adb shell rm <confirmed leftover apk paths>
```

- **If the uninstall fails** with `DELETE_FAILED_DEVICE_POLICY_MANAGER`, the app holds device admin. Have the user remove it in Settings → Security → Device admin apps, or in Safe mode.
- **Recheck afterwards:** package gone, processes gone, no Accessibility or device admin, no install-unknown-apps grants, `posture.sh` clean.

## 5. Advise

- **Factory reset** stays recommended. Once Accessibility was granted, this malware class can fetch more components that adb cannot see without root. Before the reset:
  - back up photos and contacts only (not a full Smart Switch backup);
  - take screenshots of the call log, Chrome history and bank statements for the police;
  - make sure the owner knows the new Google password.
- **After the reset:** reinstall banking apps from the Play Store only. On Samsung, turn on **Auto Blocker**. Turn USB debugging off.
- **Unsupported phone:** if the security patch is more than a year old, tell the owner the phone is past support.

## Boundaries

- Read-only until the owner confirms removal. Never sign out the user's accounts or change credentials.
- Keep the victim's personal data out of external services. See the `passive-threat-intel` skill for what may be looked up.
