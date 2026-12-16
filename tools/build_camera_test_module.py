#!/usr/bin/env python3
"""Package the pinned 2x camera candidate as a reversible systemless test."""
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = "dac314330b55c31758d9be4a4fbcd7eb95e5d762ada377578717d86334951600"
ORIGINAL = "972be577820b17984c976035dba8c2fcf2ef1ac6bde41dfce565b14a0ad0e265"

def main():
    xml = (ROOT / "vendor/etc/alice-camera-feature.xml").read_bytes()
    if hashlib.sha256(xml).hexdigest() != CANDIDATE:
        raise SystemExit("Unexpected candidate XML: stop and review.")
    out = ROOT / "out/ALice-S10P-camera-2x-test.zip"
    out.parent.mkdir(exist_ok=True)
    customize = """#!/system/bin/sh
[ "$(getprop ro.product.vendor.model)" = SM-G975F ] || abort "Wrong model"
[ "$(getprop ro.product.vendor.device)" = beyond2 ] || abort "Wrong vendor device"
[ "$(getprop ro.build.version.sdk)" = 36 ] || abort "Wrong SDK"
[ "$(getprop ro.build.PDA)" = S731BXXS6AZCH ] || abort "Wrong ROM build"
hash=$(sha256sum /system/cameradata/camera-feature.xml | cut -d ' ' -f 1)
case "$hash" in
    """ + ORIGINAL + "|" + CANDIDATE + """) ;;
    *) abort "Unexpected live camera XML; possible module conflict" ;;
esac
set_perm_recursive "$MODPATH/system" 0 0 0755 0644
"""
    with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("module.prop", "id=alice_s10p_camera_2x_test\nname=ALice S10+ Camera 2x Test\nversion=1.0\nversionCode=1\nauthor=ALice\ndescription=ROM-scoped reversible camera XML candidate; not a HAL or kernel fix\n")
        z.writestr("customize.sh", customize)
        z.writestr("system/cameradata/camera-feature.xml", xml)
    with zipfile.ZipFile(out) as z:
        if z.testzip() is not None:
            raise SystemExit("ZIP verification failed")
    print(out)
    print("Requires a working KernelSU systemless mounting backend. Install through manager; reboot, verify XML hash, test camera. Disable/remove module to roll back.")
if __name__ == "__main__":
    main()
