# Standalone encoder identification with the NUCLEO

Use the passive five-terminal EC11 and NUCLEO-F767ZI only. No carrier PCB,
radio, external supply, meter or external resistors are needed. Power and serial
communication use the ST-LINK USB port. Input pull-ups are internal, to 3.3 V.
Do not connect encoder lugs to a power pin.

| Stage | Action | Check before proceeding |
| --- | --- | --- |
| Prepare | USB only; build/program monitor-capable stand-in | Monitor recognized; drives released |
| Wire | Unplug USB; connect five encoder lugs as below | Inputs and ground only; adjacent lugs insulated |
| Capture | Reconnect; record idle, then each direction and switch separately | No lost records; correct contact sequence |
| Close | Script STOP/readback; unplug before rewiring | Monitor inactive; drives released |

## Terminal view and wiring

Look at the solder terminals with the shaft pointing **away**. Put the two
push-switch lugs above the row of three rotation lugs. Ignore mechanical ears.

```text
             rear view; shaft points away

     switch S1 o                 o switch S2
         PD14                     | ground jumper
                                  |
        LEFT o       CENTER o------+       o RIGHT
         PE9           GND                   PE11
```

This schematic drawing labels physical positions for this test, not factory A/B
markings. The common was identified by isolated resistance checks on this sample.
The two push-switch terminals can exchange roles.

| Encoder lug | NUCLEO signal | Header |
| --- | --- | --- |
| Bottom left rotation | PE9 / D6 | CN10 pin 4 |
| Bottom center common | GND | CN10 pin 5 |
| Bottom right rotation | PE11 / D5 | CN10 pin 6 |
| One upper switch lug S1 | PD14 / D10 | CN7 pin 16 |
| Other upper switch lug S2 | GND | Insulated jumper to center common |

Header mappings match the existing verified map in
[the phase-one guide](implementation/firmware-phase1-guide.md). Use board header
labels and pin numbers, not an arbitrary viewing direction. Keep all other
NUCLEO signal wires disconnected. Unplug USB before changing wires.

## Measured result for this sample

November 19, 2026: clockwise and counterclockwise captures each gave five net
quadrature cycles with opposite signs, no invalid diagonals and no lost events.
With the terminal/rear view above, **left = B, center = common, right = A** for
the current product firmware's clockwise-increase convention. Right A connects
to J3-1 blue; left B to J3-2 yellow; center to J3-5 black. The NUCLEO test used
**D6 = left**, **D5 = right**, and **D10 = switch**. The switch passed separate
released, held and released-again checks. Use the D-number labels when wiring
the NUCLEO. Factory names and other samples' pinouts remain unestablished.

## Build and run

`tools/build-firmware.ps1 -Target Standin` builds the existing NUCLEO firmware
with the added monitor. Programming is separate: select the detected F767ZI
probe, back up current flash, then program and verify using STM32CubeProgrammer.
The Pro Micro is not involved. Generated GPIO startup remains unchanged. The
runtime monitor adds pull-ups to the three existing input sense pins; STOP,
timeout and UART-loss recovery remove them and release fixture drives.

From the repository root with Python and pyserial 3.5, rediscover the ST-LINK
COM port, choose a new output filename whose parent exists, then run:

```powershell
python tools/check-encoder.py --port COM5 --seconds 20 --action clockwise --out NEW_CLOCKWISE.json
```

Wait for `CAPTURING`, then turn about five clicks slowly in the labelled
direction. **Clockwise is viewed from the knob/front**, so it looks
counterclockwise from the terminals/rear. Capture separate new files using
`--action counterclockwise`, `--action idle` and `--action switch`. During switch
capture, hold the shaft stationary and make three presses, holding each pressed
and released state about a second. Bounce can produce extra raw edges.

The firmware samples at nominal 100 µs intervals using its existing nominal
1 MHz timer. Both rotation channels use one GPIOE snapshot. It records only
changes in a 2,048-event queue; UART draining runs separately. There is no
interrupt-edge capture or calibrated bounce timing claim. Short pulses between
samples can be missed. Overflow, malformed/nonmonotonic data and sampling gaps
above a selected 500 µs slow-manual-test limit invalidate host completion.
Firmware capture duration is bounded to 90 seconds.

State bit 1 = left, bit 0 = right, bit 2 = switch. HIGH means open, LOW closed.
With left=A and right=B, `11 → 01 → 00 → 10 → 11` is positive, matching the
product decoder. Bounce reversals cancel in the net count. Invalid two-bit
jumps require inspection before accepting a direction. Four-transition cycles
are not automatically clicks. Compare labelled clockwise and counterclockwise
records before assigning project wiring A/B. Factory naming still needs an
exact matched manufacturer drawing.

Require both `complete` and `cleanup_verified`; these establish acquisition,
not automatic encoder acceptance. On host loss, the firmware stops at its own
deadline. Disconnect USB before rewiring; after reconnection send STOP and check
inactive/released state before capturing again. Decoder tests:
`python tools/bench/test_encoder.py -v`.

See [physical evidence and image identities](verification/encoder-pin-identification/2026-11-19/README.md).
