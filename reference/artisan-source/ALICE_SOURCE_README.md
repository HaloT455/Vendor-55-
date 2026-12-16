# ArtisanROM One UI 8 reference snapshot

Upstream: https://github.com/ArtisanROM-archive/ArtisanROM_old/tree/5638a7f66cdf8bc9dd43f087a96f7dfa4f9e6954

Selective reference-only copy of upstream text files, with original license. Full source is pinned as upstream/artisan-oneui8. Fetch only if needed:

    git submodule update --init --depth 1 upstream/artisan-oneui8

Not a standalone ROM build tree. Do not execute or automatically apply these scripts. Active vendor/ and manifest.json unchanged. System/Product patches are not Vendor patches. Reference text files are stored non-executable; original modes available in submodule.

Upstream Git blob SHAs:

- 94a9ed024d3859793618152ea559a168bbcbb5e2  LICENSE
- 6440364e3fd25a69c19068acb262c8045b3919f4  target/beyond2lte/config.sh
- 1dd9c2678478e668ea23dec2472208087f1aad81  target/beyond2lte/patches/camera/system/cameradata/camera-feature.xml
- 47b5a9dd1ce7aaaad4acadee2874c6202a27a5d2  platform/exynos9820/patches/vendor/customize.sh
- 1d4ec68abb07c4dae775987bf5affeb1c337a9dd  platform/exynos9820/patches/vendor/file_context-vendor
- d71163488776674e9122763766341c2785e0d451  platform/exynos9820/patches/vendor/fs_config-vendor
- df18f3732ab2d9bce1fa2afee4a4d71703d7e258  platform/exynos9820/patches/camera/customize.sh
- c8d7e498b3b0e3526f8a763da0d237387f3d562c  platform/exynos9820/patches/miscs/customize.sh
- 131ee7e3704f210c4e9b5a6598bfc33535258eeb  platform/exynos9820/patches/midas/customize.sh
