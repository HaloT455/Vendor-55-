#!/usr/bin/env python3
"""ALice S10+ hardware triage and offline camera zoom candidate generator.

No root, sysfs writes, flashing, live property changes or thermal overrides.
Run collect in each physical state; review logs before sharing.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

ZOOM_KEYS = (
    "SUPPORT_SEAMLESS_ZOOM",
    "BACK_WIDE_CAMERA_ID",
    "BACK_TELE_CAMERA_ID",
    "BACK_TELE_CAMERA_ZOOM_LEVEL",
    "DIGITAL_ZOOM_SHORTCUT_LIST",
    "SUPPORT_ZOOM_SHORTCUT_WITH_LENS_BUTTON",
)
PROPS = ("ro.product.vendor.model", "ro.product.vendor.device",
         "ro.soc.model", "ro.build.version.sdk", "ro.vendor.build.version.sdk",
         "ro.build.PDA", "ro.bootloader", "ro.build.version.oneui")

def adb(args, timeout=45):
    return subprocess.run(["adb", *args], capture_output=True, text=True,
                          errors="replace", timeout=timeout)

def collect(args):
    model = adb(["shell", "getprop", "ro.product.vendor.model"])
    if model.returncode or model.stdout.strip() not in ("SM-G975F", "SM-G975N"):
        raise SystemExit("Expected a connected Exynos S10+ (SM-G975F/N); check adb devices.")
    soc = adb(["shell", "getprop", "ro.soc.model"]).stdout.strip()
    if soc and "9820" not in soc:
        raise SystemExit("Unexpected SoC: " + soc)
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    props = {p: adb(["shell", "getprop", p]).stdout.strip() for p in PROPS}
    (out / "props.json").write_text(json.dumps(props, indent=2) + "\n")
    commands = {
        "battery": ["shell", "dumpsys", "battery"],
        "thermal": ["shell", "dumpsys", "thermalservice"],
        "camera": ["shell", "dumpsys", "media.camera"],
        "hal": ["shell", "lshal"],
        "kernel": ["shell", "uname", "-r"],
        "mounts": ["shell", "cat", "/proc/mounts"],
        "camera_package": ["shell", "dumpsys", "package", "com.sec.android.app.camera"],
        "power_supply": ["shell", 'for d in /sys/class/power_supply/*; do echo "=== ${d##*/} ==="; for k in type online present status health temp capacity voltage_now current_now current_avg input_current_limit; do if [ -r "$d/$k" ]; then printf "%s=" "$k"; cat "$d/$k"; fi; done; done'],
        "camera_ids": ["shell", "cat", "/sys/class/camera/rear/supported_cameraIds"],
        "camera_log": ["logcat", "-d", "-t", "1500", "-s", "CameraService", "CameraProviderManager", "Camera3-Device", "ExynosCamera", "SamsungCamera"],
        "power_log": ["logcat", "-d", "-t", "1500", "-s", "BatteryService", "HealthServiceWrapper", "ThermalManagerService", "healthd", "SecBatteryService"],
    }
    status = {}
    for name, command in commands.items():
        try:
            result = adb(command)
            (out / (name + ".txt")).write_text(result.stdout + result.stderr)
            status[name] = result.returncode
        except subprocess.TimeoutExpired:
            status[name] = "timeout"
    for remote in ("/system/cameradata/camera-feature.xml",
                   "/system/system/cameradata/camera-feature.xml"):
        result = adb(["pull", remote, str(out / "camera-feature.xml")])
        if result.returncode == 0:
            status["camera_feature_path"] = remote
            break
    (out / "status.json").write_text(json.dumps(status, indent=2) + "\n")
    print("Saved", out, "- review device/app identifiers before sharing.")

def load_xml(path):
    root = ET.parse(path).getroot()
    if root.tag != "resources":
        raise SystemExit("Unexpected camera-feature XML root: " + str(path))
    nodes = {}
    for child in root.findall("local"):
        name = child.get("name")
        if name in ZOOM_KEYS:
            if name in nodes:
                raise SystemExit("Duplicate zoom key: " + name)
            if "value" not in child.attrib:
                raise SystemExit("Missing zoom value: " + name)
            nodes[name] = child
    return root, nodes

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def candidate(args):
    root, current = load_xml(args.current)
    _, good = load_xml(args.known_good)
    needed = {"BACK_WIDE_CAMERA_ID", "BACK_TELE_CAMERA_ID", "BACK_TELE_CAMERA_ZOOM_LEVEL"}
    if not needed <= good.keys():
        raise SystemExit("Reference lacks explicit wide/tele IDs or tele zoom.")
    ids = set(args.hal_ids.split(","))
    wide = good["BACK_WIDE_CAMERA_ID"].get("value")
    tele = good["BACK_TELE_CAMERA_ID"].get("value")
    if wide == tele or not {wide, tele} <= ids:
        raise SystemExit("Reference camera IDs do not match verified S10+ HAL IDs.")
    if not args.confirm_matching_camera:
        raise SystemExit("Confirm reference is from S10+ with matching Samsung Camera app/HAL.")
    if args.output.resolve() in {args.current.resolve(), args.known_good.resolve()}:
        raise SystemExit("Output must be separate from source files.")
    changes = {}
    for key in ZOOM_KEYS:
        if key not in good:
            continue
        value = good[key].get("value")
        old = current[key].get("value") if key in current else None
        if old == value:
            continue
        if key in current:
            current[key].set("value", value)
        else:
            root.append(copy.deepcopy(good[key]))
        changes[key] = {"old": old, "new": value}
    if not changes:
        print("No zoom configuration differences; investigate app/HAL runtime instead.")
        return
    with args.output.open("xb") as f:
        ET.ElementTree(root).write(f, encoding="utf-8", xml_declaration=True)
    print(json.dumps({"candidate": str(args.output), "current_sha256": digest(args.current),
                      "known_good_sha256": digest(args.known_good),
                      "candidate_sha256": digest(args.output), "changes": changes,
                      "runtime_tested": False}, indent=2))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    c = sub.add_parser("collect")
    c.add_argument("output", type=Path)
    c.set_defaults(run=collect)
    z = sub.add_parser("camera-candidate")
    z.add_argument("--current", type=Path, required=True)
    z.add_argument("--known-good", type=Path, required=True)
    z.add_argument("--hal-ids", required=True, help="Comma-separated verified HAL IDs, not guesses")
    z.add_argument("--confirm-matching-camera", action="store_true")
    z.add_argument("--output", type=Path, required=True)
    z.set_defaults(run=candidate)
    args = p.parse_args()
    args.run(args)

if __name__ == "__main__":
    main()
