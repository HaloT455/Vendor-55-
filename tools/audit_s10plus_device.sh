#!/usr/bin/env bash
# Read-only, run from host with adb. No raw logcat or device identifiers.
set -eu
adb get-state >/dev/null
for prop in ro.product.vendor.model ro.product.vendor.device ro.build.version.sdk ro.build.display.id; do
  printf '%s: ' "$prop"
  adb shell getprop "$prop"
done
echo '--- Vendor mount ---'
adb shell cat /proc/mounts | grep ' /vendor ' || true
echo '--- Battery (temperature in tenths of C) ---'
adb shell dumpsys battery | grep -Ei 'wireless powered|AC powered|USB powered|status:|health:|level:|voltage:|temperature:|Max charging current:|Max charging voltage:' || true
echo '--- Readable power supply telemetry ---'
adb shell 'for s in battery wireless mfc-charger; do
  for p in online status health temp current_now current_avg voltage_now capacity; do
    f=/sys/class/power_supply/$s/$p
    if [ -r "$f" ]; then printf "%s/%s: " "$s" "$p"; cat "$f" 2>/dev/null || true; fi
  done
done'
echo '--- Selected keylayout files ---'
adb shell dumpsys input | grep -E 'KeyLayoutFile:|KeyLayoutFile=' || true
echo '--- Key 703 in relevant layouts ---'
adb shell 'for p in /system/usr/keylayout/Generic_internal.kl /system/usr/keylayout/gpio_keys.kl /vendor/usr/keylayout/gpio_keys.kl /odm/usr/keylayout/gpio_keys.kl; do
 if [ -r "$p" ]; then printf "%s\n" "$p"; grep -E "^[[:space:]]*key[[:space:]]+703([[:space:]]|$)" "$p" || true; fi
done'
echo '--- Assistant role ---'
adb shell cmd role get-role-holders --user 0 android.app.role.ASSISTANT 2>/dev/null || true
echo '--- Camera feature mapping ---'
adb shell 'for p in /system/cameradata/camera-feature.xml /system/system/cameradata/camera-feature.xml; do
 if [ -r "$p" ]; then printf "%s\n" "$p"; grep -E "BACK_TELE_CAMERA_(ID|ZOOM_LEVEL)|BACK_WIDE_CAMERA_ID|SUPPORT_SEAMLESS_ZOOM" "$p" || true; fi
done'
echo '--- Camera and thermal service ---'
for svc in sec-camera-provider-4-0 sec-thermal-1-0 health-hal-2-1-samsung; do
  printf '%s: ' "$svc"
  adb shell getprop "init.svc.$svc"
done
