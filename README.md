# ALice Vendor 55 — Galaxy S10+ Exynos
SM-G975F / beyond2lte / Exynos9820 only. Vendor base Android 12 SDK 31, G975FXXSGHWC1. S8+ belongs to Vendor-45-.

## Input and status
Canonical available input: TWRP TAR vendor.erofs.win, 1144602112 bytes, SHA256 ae73cec04470a755c6cb4fb0861ad6b84424bc362aa09de0fc6377e8a39c1ef6. 1538 files, 188 symlinks, 94 directories. The uploaded split archive could not be fully authenticated; the hash identifies the recovered TAR, not proof of the original archive.
This is a reconstruction of editable vendor files, not Samsung's original native source. No original superblock, AVB footer or root inode metadata is available. No boot or image validation yet. The vendor fstab specifies ext4, so EROFS output requires checking the actual boot ramdisk and kernel. Do not flash without confirming partition size and mount type.

## References (not replacement binaries)
- https://github.com/LineageOS/android_device_samsung_exynos9820-common/tree/lineage-19.1
- https://github.com/TheMuppets/proprietary_vendor_samsung_beyond2lte
- https://github.com/HaloT455/android_kernel_samsung_exynos9820

The binary payload is not yet uploaded; import the recovered TAR using the local importer. Preserve the original backup and its hash. Do not mix S8+ HALs or blindly replace Samsung binaries.
