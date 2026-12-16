# S10+ One UI 8 repair candidates

Baseline Vendor-55 main 575e2ab857f91e09e368cbaf10dd6bd402e1d3d5. Upstream ArtisanROM archive 5638a7f66cdf8bc9dd43f087a96f7dfa4f9e6954 remains pinned as a submodule. S8+ reference Vendor-45 commit 23f89db645143d37a644deb237f8670136ad141d: camera feature bind overlay, original native HAL preserved; no wireless-charge performance change documented. Do not import Exynos8895 binaries or DTB.

## Camera
Artisan beyond2lte XML declares BACK_TELE_CAMERA_ZOOM_LEVEL 3.0; Samsung specifies 2x optical on SM-G975F. Candidate XML changes that single value to 2.0; keeps IDs 50 and 52, all other feature settings, and existing ELF32 camera provider/UniHAL. The candidate is staged only, not active. Verify the live XML first; if already 2.0, investigate camera enumeration, actual physical camera switching and framework metadata instead. Do not assume physical IDs are validated. Reference: https://news.samsung.com/global/in-depth-look-2-spectacular-shots-made-simple-the-galaxy-s10s-groundbreaking-camera

## Bixby
Artisan upstream patches Generic_internal.kl WINK -> VOICE_ASSIST. Kernel header defines KEY_WINK as 0x2bf (703). Determine actual device-selected keylayout with dumpsys input and confirm event with getevent -lt. Patch only key 703; preserve other keys and flags. Assistant selection remains a System/framework/role issue if no handler launches. Do not remap power/volume or hard-code a specific assistant package.

## Wireless charging
ALice kernel source fb5bcd66ed044a52239c878d7cb5ce001afdf809 includes drivers/battery_v2/mfc_charger.c, sec_battery.c and arch/arm64/boot/dts/samsung/battery_data_beyond2lte_common.dtsi. The DT contains WPC thermal controls and current limits. These are kernel/DTB concerns, not arbitrary vendor build.prop settings. Keep stock charge-current, voltage, temperature, foreign-object and battery protection behavior unchanged. No proof of the running kernel/DTB or actual charging performance. Diagnose charging state, battery temperature, current and voltage with the same Qi pad, alignment, ambient temperature, battery range and screen off. Stop if abnormally hot or warnings appear. Do not raise limits or spoof temperatures.

## Read-only diagnostics
Run from a PC with authorized ADB:
    bash tools/audit_s10plus_device.sh
Press Bixby once while running adb shell getevent -lt, then Ctrl+C; provide only the relevant key event, not all raw input events.

## Offline candidate preparation
Copy actual camera XML and actual selected .kl file from the matching system/vendor partition; then run:
    python3 tools/prepare_oneui8_system_fixes.py --camera-xml ACTUAL_XML --keylayout ACTUAL_KL --output out/candidates
Script produces changed copies and diffs, never changes inputs or flashes. These are system-level candidates unless runtime evidence establishes a compatible vendor overlay; review original metadata, SELinux and actual mount paths before any integration.

No active vendor payload or manifest modification, no kernel charging change, no build or physical test. Source branch intentionally separate from main.
