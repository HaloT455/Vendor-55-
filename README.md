# ALice Vendor 55 — Galaxy S10+ Exynos
SM-G975F / beyond2lte / Exynos9820 only. Vendor base Android 12 SDK 31, G975FXXSGHWC1. S8+ belongs to Vendor-45-.

## Input and status
Canonical available input: TWRP TAR vendor.erofs.win, 1144602112 bytes, SHA256 ae73cec04470a755c6cb4fb0861ad6b84424bc362aa09de0fc6377e8a39c1ef6. 1538 files, 188 symlinks, 94 directories. The uploaded split archive could not be fully authenticated; the hash identifies the recovered TAR, not proof of the original archive.
This is a reconstruction of editable vendor files, not Samsung's original native source. No original superblock, AVB footer or root inode metadata is available. No boot or image validation yet. The vendor fstab specifies ext4, so EROFS output requires checking the actual boot ramdisk and kernel. Do not flash without confirming partition size and mount type.

## References (not replacement binaries)
- https://github.com/LineageOS/android_device_samsung_exynos9820-common/tree/lineage-19.1
- https://github.com/TheMuppets/proprietary_vendor_samsung_beyond2lte
- https://github.com/HaloT455/android_kernel_samsung_exynos9820

The binary payload and manifest were imported in commit df41b639f33b0cc0a4fb05448dc826ba057e1230; baseline/s10plus-20261216 preserves that commit. The import steps below are only for restoring from the original TAR. Preserve the original backup and its hash. Do not mix S8+ HALs or blindly replace Samsung binaries.

## Import and version control
Run on Linux with Python 3.11+ and Git:
```bash
git clone https://github.com/HaloT455/Vendor-55-.git
cd Vendor-55-
python3 tools/vendor_tool.py import /absolute/path/vendor.erofs.win
git add vendor manifest.json
git commit -m "Import S10+ vendor baseline"
git push origin main
```
All individual regular files in the recovered input are below 100 MiB. Git records executable flags and symlinks; the manifest owns Android permissions, labels, IDs and timestamps. If the TAR hash differs, stop and compare the original backup rather than bypassing the check.
Keep the baseline commit for later comparison. Make fixes on a separate work branch.

## Build candidate image
Requires erofs-utils with mkfs.erofs TAR mode and fsck.erofs extraction support (e.g. 1.8.6). Only after confirming EROFS mount support in the active boot ramdisk/kernel and obtaining actual vendor partition capacity:
```bash
python3 tools/vendor_tool.py build --confirm-erofs --partition-bytes ACTUAL_BYTES
```
For intentional edits to regular file contents, add --allow-changes. The builder checks paths, extracted file content and symlinks. It passes UID/GID, modes, timestamps and SELinux labels to mkfs via TAR, but does not independently verify on-image metadata. Output is out/vendor.img, unsigned raw EROFS, not certified flashable. Root metadata is assumed. Verify metadata and boot compatibility before flashing.

Original fstab snapshots are under reference/etc (not active overlay). Vendor/system/product/odm are declared ext4; RAMPlus is 2 GiB and four streams. Vendor property ro.product.vendor.device is beyond2, not beyond2lte; do not rewrite it just to match the common device codename.

## CI
GitHub Actions runs tools/verify_vendor.py on pushes to audit the manifest against the checked-out tree. Manual workflow dispatch can build an unsigned raw EROFS candidate only with the measured partition capacity and confirmed boot mount support. The artifact is not proof of runtime compatibility or original filesystem metadata. The default is audit only. Update manifest hashes deliberately on a separate work branch when changing payloads.
