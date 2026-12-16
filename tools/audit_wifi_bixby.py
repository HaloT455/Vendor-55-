#!/usr/bin/env python3
"""Read-only Wi-Fi and Bixby diagnostics; no property, driver or input changes."""
import argparse
import json
from pathlib import Path
import subprocess

def adb(*args):
    return subprocess.run(["adb", *args], capture_output=True, text=True, errors="replace", timeout=45)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    model = adb("shell", "getprop", "ro.product.vendor.model")
    if model.returncode or model.stdout.strip() not in ("SM-G975F", "SM-G975N"):
        raise SystemExit("Select one connected S10+ via ANDROID_SERIAL or unplug other devices")
    a.output.mkdir(parents=True, exist_ok=False)
    cmds = {
        "wifi_status": ["shell", "cmd", "wifi", "status"],
        "wifi": ["shell", "dumpsys", "wifi"],
        "link": ["shell", "ip -s link show wlan0"],
        "routes": ["shell", "ip route"],
        "input": ["shell", "dumpsys", "input"],
        "input_devices": ["shell", "getevent", "-lp"],
        "keylayouts": ["shell", 'for d in /odm/usr/keylayout /vendor/usr/keylayout /system/usr/keylayout /data/system/devices/keylayout; do for f in "$d"/gpio_keys.kl "$d"/gpio-keys.kl "$d"/Generic_internal.kl; do if [ -r "$f" ]; then echo "=== $f ==="; cat "$f"; fi; done; done'],
        "wifi_driver": ["shell", 'uname -r; for f in /sys/module/dhd/parameters/firmware_path /sys/module/dhd/parameters/nvram_path /sys/wifi/wifiver /sys/wifi/pm /sys/wifi/ant /sys/wifi/frameburst; do if [ -r "$f" ]; then echo "=== $f ==="; cat "$f"; fi; done'],
        "assistant": ["shell", "settings get secure assistant; settings get secure voice_interaction_service; cmd role get-role-holders --user 0 android.app.role.ASSISTANT"],
        "wifi_log": ["logcat", "-d", "-t", "2000", "-s", "WifiClientModeImpl", "ClientModeImpl", "WifiVendorHal", "WifiNative", "SupplicantStaIfaceHal", "wpa_supplicant"],
        "input_log": ["logcat", "-d", "-t", "1500", "-s", "InputReader", "InputDispatcher", "PhoneWindowManager", "VoiceInteractionManagerService"],
    }
    result = {}
    for name, cmd in cmds.items():
        try:
            r = adb(*cmd)
            (a.output / (name + ".txt")).write_text(r.stdout + r.stderr)
            result[name] = r.returncode
        except subprocess.TimeoutExpired:
            result[name] = "timeout"
    (a.output / "status.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Saved", a.output, "- review SSIDs, BSSIDs, MACs, IPs, device and app identifiers before sharing.")

if __name__ == "__main__":
    main()
