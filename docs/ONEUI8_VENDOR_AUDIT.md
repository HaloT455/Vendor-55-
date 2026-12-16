# ALice Vendor-55: One UI 8 audit
Target: SM-G975F / beyond2lte / Exynos9820; Android 16 system and Android 12 vendor SDK 31. Baseline df41b639f33b0cc0a4fb05448dc826ba057e1230. Upstream [ArtisanROM archive] (https://github.com/ArtisanROM-archive/ArtisanROM_old/tree/5638a7f66cdf8bc9dd43f087a96f7dfa4f9e6954).

Recursive Git trees were compared by path and Git blob SHA, not by filename alone. 192 Exynos9820 vendor patch blobs: 191 identical, one modified, zero absent. 30 explicitly imported r9sxxx camera model blobs (MIDAS, VslMesDetector, SingleTake, SWISP): 29 identical, one modified, zero absent. These are scoped lists, not a full stock firmware or full ROM comparison. See reference/artisan-oneui8-audit.json.
- Preserve local audio_effects_spatializer.xml (ViPER4Android integration).
- Preserve local midas_config.json (r9s -> r13s model mapping on line 22).
- JSQZ ueventd entry, SNAP policy add/find, handheld controls features, and three Light HAL files are already present.
- Camera provider, camera HAL, camera3 and UniHAL are ELF32; absence of ELF64 camera equivalents from LineageOS lists is not proof of a defect.
- RIL and Widevine versions differ from AOSP reference trees; no blind upgrade.
- Camera feature XML for beyond2lte, Bluetooth JNI/APEX, camera APK and other framework changes belong to System/Product. Do not copy these into Vendor.
- The checked-in vendor fstab and the pinned upstream target config both specify ext4; actual boot fstab and mounted filesystem must be checked before EROFS build.
- The baseline audit CI run 49729663431 succeeded. No image or hardware test has been performed.

No verified missing payload in these scoped upstream lists, so no vendor files were added/replaced. Next: compare active System/VNDK and boot, audit init executable paths and ELF dependencies across partitions; add only proven missing items with source SHA, metadata and isolated commits. XDA/ExtremeROM-specific fixes have not been exhaustively validated.
