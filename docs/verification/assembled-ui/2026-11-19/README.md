# Assembled UI powered through the RADIO GX16

November 19, 2026. **Brief power-path and UI-startup screen passed.**

The user connected KA3005P positive to the radio-side GX16 functional pin 2
and negative to functional pin 6. LCD, EC11 and bypass were attached. The actual
radio, microphone, NUCLEO and PCB USB were excluded by the setup instructions.
The user had no test-point access and elected a UI-only test without the OWON.

Starting output OFF was verified. Selected screening settings: 8.00 V,
100 mA current limit, OCP trip off so CC limiting remains available. These are
bench-test settings, not an established radio microphone-port current rating.
Output enable was followed by bounded repeated supply-state readback; an
unexpected disabled/CC state, voltage outside 7.8–8.2 V or current at/above
99 mA would abort. A finally action disabled output and verified shutdown.

All nine supply readbacks reported CV at 8.00 V, approximately 49–50 mA.
The user reported: **“Normal tone screen; stable until power-off.”**
The powered observation lasted approximately 15 seconds plus command/readback
overhead. Final readback: output disabled, 0 V, 0 A. Stored setpoints remain
8.00 V and 100 mA, OCP off; output remains OFF. Raw states and the operator
observation are retained in [gx16-ui-power.json](gx16-ui-power.json).

This establishes operation through the tested GX16 power/return path and stable
visible UI startup under this load. Supply readbacks are low-rate internal
telemetry, not independently calibrated or synchronized voltage/current samples.
No internal 5 V measurement, transient/thermal qualification, radio-port supply
acceptance, radio PTT, audio or remaining connector-contact test was performed.
The earlier user checks independently established that a short EC11 press opens
the menu, clockwise clicks advance Presets → Manual → Back, and the bypass
switch changes its displayed state. Those interactions were not repeated in
this brief GX16-powered run.
