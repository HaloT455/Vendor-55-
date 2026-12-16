# Wireless charging: S8+ reference for S10+

This is a source comparison, not an active charging patch. The user reports a cooler S8+ when charging wirelessly. That observation does not by itself isolate vendor, kernel, charger, battery condition or workload.

## Reviewed sources
- Vendor-45- unified manifest: https://github.com/HaloT455/Vendor-45-/blob/work/s8plus-newdat-unified-20261126/source/newdat-unified/manifest.json
- S8+ thermal service: https://github.com/HaloT455/Vendor-45-/blob/baseline/test7/vendor/etc/init/vendor.samsung.hardware.thermal@1.0-service.rc
- S10+ thermal service: https://github.com/HaloT455/Vendor-55-/blob/main/vendor/etc/init/vendor.samsung.hardware.thermal@1.0-service.rc
- S8+ DTS (blob aab17c9510f9b1fe8e8d922dea00858681457356): https://github.com/HaloT455/dream2lte-45/blob/alice-unified/arch/arm64/boot/dts/exynos/battery_data_dream2lte_common.dtsi
- S8+ selected board includes battery_data_dream2lte_eur_09.dtsi, which includes the common file.
- S10+ DTS (blob b32a277d76ceba9b9401ddcc201a2c00381efa00): https://github.com/HaloT455/android_kernel_samsung_exynos9820/blob/main/arch/arm64/boot/dts/samsung/battery_data_beyond2lte_common.dtsi
- S8+ driver: https://github.com/HaloT455/dream2lte-45/blob/alice-unified/drivers/battery/sec_battery.c
- S10+ driver: https://github.com/HaloT455/android_kernel_samsung_exynos9820/blob/main/drivers/battery_v2/sec_battery.c

## Findings
The thermal service init files have identical Git blob SHA 6013e196b29740999829b643e32801fc686bfff0. S8+ has vendor.samsung.hardware.health-service (AIDL); S10+ baseline has Samsung Health HIDL 2.1. Neither fact establishes a charging bug. Preserve model-specific HALs.

Both DTS sources use MFC wireless charging, but S8+ has MAX77865 and S10+ MAX77705 with different ADC tables, GPIO and foreign-object detection data.

| Parameter | S8+ source | S10+ source |
|---|---:|---:|
| wpc_high_temp | 380 | 380 |
| wpc_high_temp_recovery | 360 | 360 |
| sleep_mode_limit_current | 500 | 800 |
| siop_hv_wireless_input_limit_current | 600 | 700 |
| wpc_charging_limit_current | 600 | 1000 |
| wpc_input_limit_current | not separate in inspected S8+ common DTS | 600 |

Important: wpc_charging_limit_current is used to cap input current in the inspected S8+ driver, whereas the S10+ driver separately caps input current and battery charging current. Do not transplant that value by name. WPC sleep_mode is a particular high-voltage wireless mode, not CPU suspend or generic screen-off behavior. SIOP limits are conditional, not general maximums. The active device tree and running kernel are not established by repository contents.

## Next validation
Capture ADB over trusted Wi-Fi with physical USB unplugged. Confirm wireless powered true, USB powered false and AC powered false using dumpsys battery. Compare regular and fast wireless charging with the same pad, alignment, ambient temperature, starting charge level and screen-off workload. Capture Health/Thermal status, power_supply readings and current governor. Stop charging if excessive heat, battery warning or abnormal behavior occurs. Battery condition matters; do not bypass authentication, thermal, swelling, FOD, current or voltage protections.

If the active Exynos9820 kernel matches the reviewed source, evaluate conservative reductions in the existing high-voltage wireless sleep-mode and SIOP input caps on a separate kernel branch, not a vendor property or a blanket cross-SoC transplant. No claim that these changes will increase charge speed. No charging files have been modified by this document.
