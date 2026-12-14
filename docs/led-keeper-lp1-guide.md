# Fit and assemble the LP1 LED keeper board

Use the user's selected **Makera single-sided FR4 blank, 1.5 mm thick**,
held **copper-up on sacrificial backing without the jig**. The manufacturer lists
the thickness and 150 × 100 mm blank size in its
[blank-PCB specification](https://www.makera.com/products/1-5mm-blank-pcb-boards-1).
The finished PCB is 36 × 26 mm. Keep the printed C1 panel, keeper, inserts and
two M3 × 8 socket-head screws unchanged. Follow the
**[single-setup Carvera CAM guide](led-keeper-lp1-cam-guide.md)** for machining.

| Sequence | File / action | Support and holding | Check before proceeding |
| --- | --- | --- | --- |
| 1. Check XY | [1:1 paper template](../manufacturing/led-keeper-lp1/lp1-fit-template.pdf) | Hold against keeper rear; print at Actual size | 50 mm ruler, 26 mm LED spacing and 16 mm screw spacing |
| 2. Hold stock | [No-jig stock layout](../electronics/led-keeper-lp1/led-keeper-lp1-carrier.kicad_pcb) | Copper-up tape/CA bond on continuous sacrificial backing | Stable, flat stock; lower-left XY0 and copper-surface Z0/map |
| 3. Fabricate | [Carvera programs 10 / 50](led-keeper-lp1-cam-guide.md) | Same bond, XY0, copper Z0/map | Inspect isolation, then eight electrical and two mounting holes |
| 4. Separate last | [Program 60](../manufacturing/led-keeper-lp1/review-nc/60-tabbed-separation.nc) | Same setup; two native holding tabs | Support part, release, trim/deburr tabs, accept outline and holes |
| 5. Dry assemble | Bare LP1, two long-lead LEDs, original keeper | Radio off; panel supported front-down on a soft clean surface | PCB seats flat; LED bodies fit; no bending or enlargement of printed holes |
| 6. Solder and test | [Wire/polarity view](images/led-keeper-lp1/solder-side.png) | Remove keeper/PCB/LED subassembly from panel and support it | Correct LED height, no shorts, four proper wire connections |
| 7. Install | Original two M3 × 8 screws | PCB against keeper rear, original keeper against panel | Gentle retention, no board bow, both indicators work |

## Parts, tools and fixed interfaces

| Item | Quantity / use |
| --- | --- |
| LP1 single-sided 1.5 mm PCB | One, from the selected Makera blank |
| Red and green two-lead 5 mm LEDs | One each, matching the existing panel; long untrimmed leads |
| Existing C1 keeper, inserts, M3 × 8 screws | Reuse keeper and two existing screws; no new enclosure hardware |
| Existing J6 harness | Four 26 AWG wires: red, black, green, black |
| Soldering station, electronics solder/flux, cutters, tweezers | Hand assembly on the copper face |
| Multimeter with continuity and diode modes | Polarity, connections and isolation checks |
| Calipers, deburring tool, soft panel support | Fit and edge checks |
| Carvera Air, two selected cutters and sacrificial backing | [Saved CAM settings and setup](led-keeper-lp1-cam-guide.md); no jig or registration pins |

The PCB adds an electrical termination surface; copper is needed for solderable
pads and durable separate connections, so a printed insert cannot provide this
function. The existing screws provide serviceable clamping into the existing
metal inserts. No new washers, standoffs or bought brackets are required.

![Panel-facing dimensions](images/led-keeper-lp1/mounting-layout.png)

The front/panel-facing board view has origin at its upper-left. D1 is PTT on the
left and D2 is BYP on the right. When looking inside the enclosure at the solder
side, their left/right order reverses. Use labels, not memory of a front view.
Square LED pad 1 = cathode K (−); round pad 2 = anode A (+). Both LEDs use 2.54 mm
lead pitch. Existing keeper lead passages remain 4.5 mm; PCB LED drills are 1.0 mm.

| Interface | Current dimension / basis |
| --- | --- |
| LEDs | 26 mm center spacing, from saved C1 keeper/panel geometry |
| Screws | 16 mm center spacing; PCB holes 3.4 mm, matching keeper clearance |
| PCB | 36 × 26 × 1.5 mm; same XY envelope as keeper bridge |
| Body rear to PCB front | 6.9 mm, calculated from keeper's existing axial stack |
| Screw grip stack | 3.0 mm keeper + 1.5 mm PCB = 4.5 mm |
| Remaining M3 × 8 engagement | 8 − 4.5 = 3.5 mm, calculated; original 4 mm inserts retained |
| Wire terminations | Four 3 mm copper pads with 1.2 mm holes; wire enters from solder side |
| Copper routes / gap | Selected 0.8 mm traces; exported minimum gap 0.74 mm |
| Screw-head copper exclusion | Selected radius 3.25 mm around each screw center |

The unspecified stocked LED assortment has no exact package drawing. Native fit
checked 0.8 mm diameter lead envelopes on 2.54 mm centers. Use leads that enter
the board freely, with at least 9 mm of usable length behind the LED body.
Do not force the epoxy body or enlarge existing panel/keeper holes. Previously
trimmed LEDs may need replacement with the same style on full-length leads.

## 1. Accept the paper and bare-board fit

1. Print the linked PDF at **100% / Actual size**, with page fitting disabled.
   Measure its 50 mm ruler. Cut out the rear-view rectangle and pierce the two
   screw centers. Place it against the keeper's back. Both screws and lead
   passages must align. Paper acceptance checks XY only, not thickness or LED height.
2. Power down and disconnect the radio/controller supply before accessing the
   panel. Support the panel's face without loading its display, toggle or connectors.
   Keep the keeper's two screws together. Do not disturb the existing inserts.
3. Once fabricated, clean copper, deburr both faces and clear every drilled hole.
   Keep glass fibers/dust out of the enclosure. PCB holes must not require force.
4. Place the bare PCB against the keeper's flat rear bridge, **bare FR4 toward
   keeper; copper toward the enclosure interior**. Fit both M3 × 8 screws lightly.
   Accept a flat, unbowed board with no screw-head contact on copper. Stop for any
   mismatch; resolve the PCB geometry rather than modifying the printed enclosure.

## 2. Machine the single-sided board

Use the **[Carvera CAM guide](led-keeper-lp1-cam-guide.md)** and the supplied
[editable FreeCAD CAM](../mechanical/pcb/led-keeper-lp1-cam.FCStd). The three
[Carvera-posted review programs](../manufacturing/led-keeper-lp1/review-nc/)
isolate copper, interpolate/pocket holes and profile the board with two tabs.

There are no registration holes, jig setup or physical flip. All three programs
retain the same copper-up bond, lower-left blank XY0, exposed-copper Z0 and height
map. The guide supplies exact tools, trial settings, backing, tool-change and
inspection steps. Controller preview and physical cut acceptance remain pending.

![No-jig stock layout](images/led-keeper-lp1/carrier-layout.png)

## 3. Fit the LEDs and solder outside the panel

![Axial arrangement](images/led-keeper-lp1/installed-section.png)

1. Before trimming, identify each LED's A/K with its body marking and a meter diode
   test. Record which physical lead enters the square K pad. Main-board J6 is
   disconnected during soldering; never test directly from a voltage source.
2. Insert the red LED in PTT and green LED in BYP from the panel rear, lenses facing
   outward. Pass their leads through the unchanged keeper and then PCB. Align
   to 2.54 mm pitch without stressing the body. The LED bodies seat against the
   existing panel seats; the keeper retains them. **Do not seat LED bodies on PCB.**
3. Fit the original screws gently. Confirm both LED bodies are seated and the
   PCB touches the keeper rear, leaving the calculated 6.9 mm body-to-PCB gap.
   Mark the lead positions at the board and hold the stack so nothing slides.
4. Remove the two screws and lift the keeper/PCB/LED subassembly away from the
   panel as a unit. Support it on a nonflammable surface with both LED bodies
   and the PCB held at their accepted height. The keeper becomes captive between
   the LED bodies and soldered PCB; this is intentional. No iron work takes place
   against the panel/display.
5. Tack one lead per LED from the copper side, let it cool, and repeat the dry fit.
   Confirm height and polarity before soldering the second lead. Use a clean,
   tinned temperature-controlled iron and flux so joints wet promptly. Avoid
   prolonged/repeated heating: PLA is immediately behind the PCB. Let the stack
   cool between joints and stop if the keeper moves or softens. Iron temperature
   depends on the solder in use; no physical soldering recipe has been qualified
   for this stack. Trim leads after acceptance, leaving a low smooth fillet.
6. Tin the four wire pads and stripped ends of the existing 26 AWG harness. Lay
   short stripped ends on their copper pads or insert only a short tip into each
   hole from the copper side; keep the wire ends from protruding through the
   board into the keeper. Solder and cool off-panel. The holes and large pads give
   attachment options without a new connector.

![Wire and LED polarity from inside the enclosure](images/led-keeper-lp1/solder-side.png)

| Pad label | Wire | Existing main-board end | LED connection |
| --- | --- | --- | --- |
| J1 / PTT+ | Red | J6-1, `/LED_PTT_ANODE` | D1 round pad 2 / A |
| J2 / PTT− | Black | J6-2, GND | D1 square pad 1 / K |
| J3 / BYP+ | Green | J6-3, `/LED_BYPASS_ANODE` | D2 round pad 2 / A |
| J4 / BYP− | Black | J6-4, GND | D2 square pad 1 / K |

There are **no resistors on LP1**: R6/R7 on the main board remain in series. Keep
the existing harness service slack and strain relief; solder pads are not cable
anchors. Route the bundle clear of the LCD, toggle and cover slide path. Wires
exit on the copper side; nothing is trapped between the PCB and keeper.

## 4. Inspect, install and accept

1. Clean flux as appropriate for the solder/flux used and let the assembly dry.
   Inspect at magnification for bridges, lifted pads, sharp lead ends and PLA
   distortion. Check that screw keepout circles remain free of copper/solder/wire.
2. With J6 disconnected, measure continuity J1→D1 A, J2→D1 K, J3→D2 A and
   J4→D2 K. Each intended copper path should be approximately probe resistance.
   Cross-channel combinations must remain open. Within each LED pair, diode
   conduction in one direction is expected and is not a copper short.
3. Refit the subassembly using the two original M3 × 8 screws. Hold the board
   flat while tightening only enough to retain it. The calculated engagement
   is 3.5 mm into the original insert; no longer screws or metal washers are
   required. Accept no rocking, bowing, lead loading or change to lens position.
4. Reconnect the existing four-wire J6 harness, close the cover and check service
   access. Power up using the normal controller/radio setup. Exercise the bypass
   indicator. Check the PTT indicator using the established bench test setup
   rather than introducing an unintended on-air transmission. A dark/swapped
   indicator calls for power off, polarity/continuity checks, then harness correction.
5. Record bare-board fit, LED height/polarity, screw retention, cable clearance
   and both indicator results in `docs/verification/led-keeper-lp1/`. Physical
   acceptance is pending until those checks are completed.

## Current verification and limits

Native KiCad 10 ERC and product DRC/parity have zero errors/warnings/unrouted
items. Carrier DRC has zero geometry findings; it has no separate schematic,
so carrier equivalence to the checked product is verified by exact translated
UUID/pad/net readback. Parsed Gerber/Excellon agree with all eight electrical
pads, ten product holes and ten stock-layout holes. A separate F.Cu plot is empty.
Native FreeCAD CAM jobs reopen with valid paths and two holding tabs; independent
Carvera NC checks pass. Native enclosure checks show zero interference with the unchanged saved C1 keeper,
panel, base and sliding cover, with clear screw and lead paths. Illustrations and
the 1:1 PDF were visually reviewed. These are digital results, not a machine run
or physical fit test. See the [verification record](verification/led-keeper-lp1/README.md).

The user selected Makera single-sided stock; the inventory store has no matching
blank entry and unknown LED/tool counts, while the machine's capability record
lacks the complete process/envelope declaration. Those catalog gaps remain
separate from the selected stock and completed design. No inventory was changed,
no stock was reserved, and no hardware was ordered or operated.
