#!/usr/bin/env python3
"""Read-only reproduction snapshots for intermittent camera and dual Bluetooth audio."""
import argparse
import json
from pathlib import Path
import subprocess

def adb(*args, timeout=40):
    return subprocess.run(["adb", *args], capture_output=True, text=True, errors="replace", timeout=timeout)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("state", choices=["wifi-only", "dual-bt", "camera-ok", "camera-fail"])
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if adb("shell", "getprop", "ro.product.vendor.model").stdout.strip() not in ("SM-G975F", "SM-G975N"):
        raise SystemExit("Select the S10+ with ANDROID_SERIAL.")
    a.output.mkdir(parents=True, exist_ok=False)
    commands = {
        "wifi_status": ("shell", "cmd", "wifi", "status"),
        "wifi_link": ("shell", "ip", "-s", "link", "show", "wlan0"),
        "wifi": ("shell", "dumpsys", "wifi"),
        "bluetooth": ("shell", "dumpsys", "bluetooth_manager"),
        "audio": ("shell", "dumpsys", "audio"),
        "audio_policy": ("shell", "dumpsys", "media.audio_policy"),
        "audio_flinger": ("shell", "dumpsys", "media.audio_flinger"),
        "camera": ("shell", "dumpsys", "media.camera"),
        "camera_overlay": ("shell", 'getprop ro.build.PDA; getprop ro.product.vendor.device; getprop ro.build.version.sdk; grep -E " /vendor |camera-feature.xml" /proc/mounts; for f in /system/cameradata/camera-feature.xml /vendor/etc/alice-camera-feature.xml; do if [ -r "$f" ]; then sha256sum "$f"; grep -E "BACK_(WIDE|TELE)_CAMERA|SUPPORT_SEAMLESS_ZOOM" "$f"; fi; done'),
        "kernel": ("shell", "uname", "-r"),
        "events": ("logcat", "-d", "-t", "3500", "-s", "CameraService", "CameraProviderManager", "Camera3-Device", "ExynosCamera", "SamsungCamera", "AudioFlinger", "AudioPolicyManager", "AudioService", "A2dpService", "bt_stack", "btif_av", "WifiClientModeImpl", "ClientModeImpl", "WifiVendorHal", "WifiNative"),
    }
    status = {"state": a.state, "commands": {}}
    for name, cmd in commands.items():
        try:
            r = adb(*cmd)
            (a.output / (name + ".txt")).write_text(r.stdout + r.stderr)
            status["commands"][name] = r.returncode
        except subprocess.TimeoutExpired:
            status["commands"][name] = "timeout"
    (a.output / "status.json").write_text(json.dumps(status, indent=2) + "\n")
    print("Saved", a.output, "- inspect logs for SSIDs, addresses, app and device identifiers before sharing.")

if __name__ == "__main__":
    main()
