# R14 runtime findings (SM-G975F, One UI 8)

Device kernel reported 4.14.356-openela-rc1-ALice-S10P-EA-R14-CameraStability+, built 2026-12-02. Candidate vendor V2 booted, but zoom above 2x fails and physical Bixby does not invoke the selected ChatGPT assistant.

## Tele camera
Two reproduced sequences in the supplied filtered kernel log: sensor 4 (3P9) standby stream-off succeeds, sensor 2 (S5K3M3, sensor ID 33) standby stream-on is requested, then controller 108d0000.hsi2c reports NO ACK at 400 kHz. There are 586 NO ACK log lines across the capture, not 586 independent incidents. Frame counter read fails with -ENXIO (-6), stream-on wait expires and cis_recover_stream_on also fails. Earlier 3M3 global register initialization succeeds. This points to lost sensor communication during switching; power/reset/clock/shared resource state and physical connection remain possible causes.

The kernel repository has branch alice-s10plus-r14-camera-stability-20261202. Its sensor-peri source has matching recovery log sites, but its device-sensor source line numbers differ from the running binary. Exact build provenance is not established. Do not change regulator voltages, fake stream-on success, disable ESD reporting, or transplant another SoC HAL. Compare against a known-good S10+ kernel/ROM and verify tele independently, then trace GPIO, clock and I2C pin state transitions in the exact running kernel source.

## Bixby
Earlier getevent showed scan code 703. Active keylayout is /system/usr/keylayout/Generic_internal.kl, mapping 703 to VOICE_ASSIST. Selected assistant role and voice interaction service are ChatGPT. User confirms root cmd voiceinteraction show opens the assistant; physical key does not. Shell permission exception is not evidence of physical-key failure. Framework capture contains no explicit physical key dispatch for 219/231/703; it also records a previous assistant service restart. Verify current GPIO event and framework dispatch during a marked physical press, and compare normal versus long press ASSIST/VOICE_ASSIST. Do not grant signature permissions or install a privileged daemon to bypass dispatch.

## Status
V2 camera XML overlay was not visible in PID 1 mountinfo and system XML remained 3.0. No validated functional fix for either defect. No vendor or kernel code changed in this documentation commit. Do not advertise a new image as fixed.
