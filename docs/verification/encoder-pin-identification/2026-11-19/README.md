# Physical encoder contact identification

**Contact identification complete, November 19, 2026.** Owned passive WWZMDiB EC11; no verified
manufacturer drawing for this exact sample. Factory A/B names are not established.

Orientation for these observations: terminal/rear view, shaft pointing away,
two push-switch terminals above and three rotation terminals below. Left/right
refer to that rear view. Clockwise motion will be defined from the knob/front view.

The isolated encoder was checked using the OWON XDM1251, firmware V1.0.1.0.4,
COM15. `meter-preparation.json` retains the setup and shorted-lead observations
(0.1537–0.1589 Ω). Resistance autorange, rate S, secondary off, math off.

Operator observations:

- Center-to-left initially appeared OL to approximately 90 MΩ. USB readback in
  `center-left-readback.json` showed OL on the 100 MΩ range; this did not establish
  a closed contact.
- After securing contact and pausing between detents, center-to-left reached
  approximately 0.2 (unit was not separately confirmed in that reply).
- Center-to-right alternated between OL and approximately 0.2 Ω, explicitly
  confirmed by the operator.

These observations are consistent with the center rotation common and two outer
rotation contacts. They do not establish A/B phase or clockwise direction.
The meter was restored to DCV/autorange/S with readback in `meter-finished.json`.

The user has no PCB available and selected standalone NUCLEO serial acquisition.
The scope/PCB setup was never confirmed or powered. Follow the
[standalone wiring guide](../../../encoder-identification-guide.md).
The current product firmware counts `11 → 01 → 00 → 10 → 11`
as positive, with A in the high bit and B in the low bit
(`firmware/icom_ctcss/control.cpp`, `config.h`, `icom_ctcss.ino`). Thus the desired
clockwise sequence has A falling before B from the both-open state.

## NUCLEO monitor preparation

The user confirmed ST-LINK USB only, no signal wires and meter removed from
the encoder. Added the runtime input-only monitor to the existing stand-in,
leaving generated startup configuration unchanged. Release build succeeded:
18,972 bytes FLASH and 22,544 bytes RAM; application modules use extra warnings
as errors. The five offline decoder tests passed (forward, reverse, bounce
reversal, invalid diagonal and independent switch). No product MCU was flashed.

STM32CubeProgrammer 2.21.0 detected the selected NUCLEO-F767ZI, device ID 0x451,
Rev Z, 2 MiB flash, 3.25 V. Read its full previous flash to the retained recovery
backup `.agent-scratch/encoder-identification-2026-11-19/nucleo-before.bin` before
programming. New HEX download verification succeeded; see
`nucleo-programming.log` and `monitor-image-manifest.json`. The backup remains
needed for recovery; the normal build directory holds ELF symbols and map.

USB-only monitor captures (`usb-only-monitor.json` and final repeat
`usb-only-monitor-final.json`) read initial state 7: both contacts and switch
HIGH with the internal pull-ups. No changes, no lost events, maximum sampled
gap 234 µs, nominal sample interval 100 µs. Both stopped automatically and
verified inactive monitor, drive=0 and armed=0. This validates the serial path
and floating-input pull-up behavior; it does not yet identify the encoder's
physical direction, switch or detent behavior. Encoder wiring and physical
rotation captures are pending acceptance.

## Push-button check with only the switch wired

After two earlier motion captures remained all-HIGH, the operator suspected poor
connections and requested that the switch be tested first. Neither earlier
rotation capture established A/B or an encoder defect. For this check only the
two switch lugs were wired: one to CN10-5/GND, the other to CN7-16/PD14. All three
rotation lugs were disconnected. Each action was confirmed before a separate
stationary capture, avoiding a timed movement window.

| Operator-confirmed condition | Record | Switch reading | Full state |
| --- | --- | --- | --- |
| Released | `button-released.json` | HIGH | 7 |
| Held down throughout acquisition | `button-held.json` | LOW | 3 |
| Released again | `button-released-again.json` | HIGH | 7 |

All three acquisitions completed with no changes during the held state, no
lost events, and maximum sampling gaps 233–235 µs. Cleanup verified monitor
inactive, armed=0 and drive=0 after each. The push switch closes to ground when
pressed and opens when released; its ground and PD14 connection worked in this
setup. These separate held-state checks do not measure transition bounce or
timing. Zero recorded press/release edges is expected: each capture started
after the requested state was already established. Rotation pin identity and
clockwise A/B assignment remain unestablished.

## Confirmed rotation and final project mapping

The operator requested D-number names. The final working test wiring was
**left to D6/PE9**, **right to D5/PE11**, **switch to D10/PD14**, with center
common joined securely to the verified switch ground. These left/right names
use the rear view: shaft away, switch pair above, three rotation lugs below.

The operator confirmed about five clicks while each acquisition was active.
Directions were explicitly defined from the knob/front view.

| Motion | File | Net transitions with left=A, right=B | Cycles | Invalid diagonals | Lost events | Maximum gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Clockwise | `rotation-rewired-clockwise.json` | −20 | −5 | 0 | 0 | 288 µs |
| Counterclockwise | `rotation-rewired-counterclockwise.json` | +20 | +5 | 0 | 0 | 271 µs |

Clockwise raw states began `7 → 6 → 4 → 5 → 7`: switch stayed HIGH while
the right rotation contact closed first. Counterclockwise began
`7 → 5 → 4 → 6 → 7`. Reverse motion contained 21 positive and one negative
transition, net +20; that brief reversal canceled. Its cause was not isolated.
No press/release edges occurred in either rotation test. Both acquisitions
completed and verified cleanup (inactive, armed=0, drive=0).

For clockwise increase with the current product decoder, the confirmed mapping
is therefore **rear LEFT = B → J3-2 yellow**, **CENTER = C → J3-5 black**,
**rear RIGHT = A → J3-1 blue**. The two switch lugs remain interchangeable:
one to J3-3 violet, one joined to C. Leave J3-4 empty for this bare encoder.
The observed five cycles agree with the operator's approximately five clicks;
this does not independently qualify all detents, speeds or firmware debounce.

Updated the wiring guide to W1.3 and the two EC11 figures, visually reviewed
both images, and reran the documentation/connectivity checks against unchanged
retained native-design exports. Native KiCad sources were not changed. The
monitor firmware is left installed but inactive; unplug ST-LINK USB before
removing or changing encoder wiring. The pre-programming recovery backup remains
in the task scratch directory identified above. Exact evidence and output hashes
are retained in `completed-identification-manifest.json`.
