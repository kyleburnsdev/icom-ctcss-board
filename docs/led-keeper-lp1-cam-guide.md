# Machine LP1 on the Carvera Air — one copper-up setup

Use the selected **Makera single-sided 150 × 100 × 1.5 mm FR4 blank**, copper up,
bonded flat to continuous sacrificial backing. **No jig, pins, registration holes
or physical flip.** The board stays bonded until all three programs finish.
The printed enclosure and keeper are unchanged.

| Order | Exact program | Holding / work reference | Stop and accept before next program |
| --- | --- | --- | --- |
| 1 | [10-copper-isolation.nc](../manufacturing/led-keeper-lp1/review-nc/10-copper-isolation.nc) | Copper up, tape/CA bond, exposed-copper Z0 and height map | Four independent nets; clean isolation with pads/traces intact |
| 2 | [50-component-and-mount-holes.nc](../manufacturing/led-keeper-lp1/review-nc/50-component-and-mount-holes.nc) | Same bond, XY0, copper Z0 and map; T3 0.8 mm corn bit | Four 1.0 mm LED holes, four 1.2 mm wire holes and two 3.4 mm mounting holes |
| 3 | [60-tabbed-separation.nc](../manufacturing/led-keeper-lp1/review-nc/60-tabbed-separation.nc) | Same T3, bond and datums | Finished outline retained by two 2 mm wide × 0.5 mm thick tabs |
| 4 | Release, trim and clean | Spindle stopped; support small board while releasing bond | Accept bare PCB, then follow the [assembly guide](led-keeper-lp1-guide.md) |

The NC is **review output pending controller preview and physical setup/cut
acceptance**. The native CAM and posted checks are complete; no machine run is
claimed. There is no registration-preparation program to run or skip.

## Files, tools and settings

Open the editable [FreeCAD CAM file](../mechanical/pcb/led-keeper-lp1-cam.FCStd).
It contains three native jobs, their model/stock references, tool controllers,
Engrave/Helix/Pocket/Profile operations, a native holding-tag dressup and a
`SetupSummary` sheet. The [KiCad stock layout](../electronics/led-keeper-lp1/led-keeper-lp1-carrier.kicad_pcb)
and [native stock artwork](../manufacturing/led-keeper-lp1/single-setup-stock/)
contain only the ten product holes. The whole blank is temporary support stock.

| Tool / operation | Saved setting | Basis |
| --- | --- | --- |
| T2 Makera metal engraver | 30° included angle, 0.2 mm tip, 3.175 mm shank, single flute | Selected in-stock inventory type `makera-metal-engraving-30deg-0-2` |
| T2 copper isolation | 12,000 RPM; XY 100 mm/min; plunge 30 mm/min; Z −0.10 mm | Selected initial trial settings, not a physical qualification |
| Isolation geometry | Centerline offset 0.20 mm from merged native copper; curve approximation ≤0.002 mm | Selected geometry allowance |
| Effective V groove width | 0.25359 mm at 0.10 mm depth; ideal native-copper margin 0.0732 mm | Calculated from 0.2 + 2 × 0.10 × tan(15°) |
| T3 Makera TiN corn bit | 0.8 mm cutting diameter, 5.5 mm cutting length, 3.175 mm shank | Inventory type `makera-tin-corn-0-8x5-5`; a burr cutter, not a twist drill |
| 1.0 mm holes | 12,000 RPM; XY 100 mm/min; plunge 50 mm/min; helix step 0.02 mm | Selected initial trial; four holes |
| 1.2 mm holes | 12,000 RPM; XY 150 mm/min; plunge 50 mm/min; helix step 0.04 mm | Selected initial trial; four holes |
| 3.4 mm mounts / outside profile | 12,000 RPM; XY 300 mm/min; plunge 50 mm/min; stepdown 0.30 mm | Selected initial trial; native cutter compensation |
| Hole / outline final Z | −1.65 mm = −1.50 mm board −0.15 mm breakthrough | Calculated; enters sacrificial support |
| Backing | Continuous sacrificial material with ≥3 mm usable thickness below board | Selected protection requirement; existing spoilboard may serve if suitable |
| Retracts | Safe height +2 mm; clearance +15 mm | Saved native settings; metric +15 mm retract precedes every program's tool change |
| Holding tabs | 2 mm wide; 0.5 mm retained substrate; centers (75,37) and (75,63) mm | Native tag dressup; its height above final Z is 0.65 mm to include breakthrough |

For circular interpolation, tool-center feed differs from the contact feed:
100 mm/min on the 1.0 mm bore corresponds to about 500 mm/min at the hole wall;
150 mm/min on the 1.2 mm bore corresponds to about 450 mm/min. These are geometric
calculations, not manufacturer feed recommendations. Corn geometry has no verified
effective flute count here, so no unsupported chip-per-tooth claim is made.

Have the two listed cutters, the Makera blank, flat sacrificial backing, the
existing suitable tape/CA bonding supplies, calipers, an edge deburring tool,
dust extraction and a meter for continuity/isolation. The inventory preflight
still lacks a blank entry, full counts and a declared machine process envelope;
the user's Makera blank choice is established. Trial settings and this model do
not replace inspection of the actual tools, backing and machine setup.

## 1. Hold the stock and establish the one work frame

![Copper-up stock and product location](images/led-keeper-lp1/carrier-layout.png)

1. Clean the blank and support. Lay the **150 mm side along machine X and the
   100 mm side along Y**, copper facing upward. Keep the support flat and fully
   under the PCB, including the cutout. A ≥3 mm sacrificial layer leaves a nominal
   2.85 mm below the selected 0.15 mm breakthrough; adhesive/tape thickness adds
   to the actual stack and must not conceal gaps beneath the PCB.
2. Bond the blank to the support using the established tape/CA method. Keep
   adhesive out of the cutting region where possible and let the bond cure fully.
   The bond retains both the surrounding blank and the small product. The tabs
   provide additional retention during the final outline. Do not rely on loose
   stock resting on the machine bed.
3. Use **G54 XY0 at the lower-left corner of the copper-up blank**, viewed as in
   the drawing. Establish **Z0 on the exposed copper**, and take a thorough height
   map before isolation. The cutting region lies within X56.6–93.4 and
   Y36.6–63.4 mm; a map covering X55–95 / Y35–65 mm includes the cut region.
   Keep the original copper map available and active through all three programs.
4. The saved artwork is native, unmirrored CAD data. CAM applies its face mapping
   once: **work X = 200 − KiCad X; work Y = 150 − KiCad Y** for the stock source.
   Equivalently, Gerber Y has the opposite sign, giving **work X = 200−Gerber X,
   work Y = 150+Gerber Y**. Do not apply another mirror or add a jig's 0.10 mm offset.
   The asymmetric J1 wire pad is at work **(82,42)** and J2 at **(88,42)**.
5. Check the actual holder, cutter stickout, dust shoe and any support clamps
   against every traverse and the +15 mm retract. Keep clamps out of the program
   region and its holder envelope. The 0.8 mm bit's nominal 5.5 mm cutting length
   exceeds the 1.65 mm commanded depth; actual clamping/stickout still must leave
   the collet and shank clear. Do not expose only enough flute to barely reach.

There is no aluminium-floor work zero in this setup. Negative Z is intentional
and protected by sacrificial backing. **Do not remove/reseat the PCB, change XY0,
probe a new work surface or re-zero Z between programs.** Tool changes need the
Carvera's normal tool-length measurement/setting while preserving G54 copper Z0.
If the bond moves or the work reference is lost, stop and restore the setup before
running further cuts; simply continuing the next file would no longer be valid.

## 2. Preview, isolate and inspect

![Actual posted motion](images/led-keeper-lp1/cam-posted-motion.png)

1. Load program 10 in the Carvera controller preview. Confirm metric G21,
   absolute G90, G54, T2, the expected cutting region, Z−0.10 and +15 mm retract.
   It must show only the four copper-isolation loops. Use the controller's normal
   setup/dry-run procedure to check travel and clearance before cutting.
2. Fit the selected 30° / 0.2 mm-tip metal engraving bit as T2, inspect the tip,
   measure/set tool length through the controller's normal procedure, and retain
   the original copper Z0/map. A chipped or incorrect tip changes groove width.
3. Run program 10 only after accepting workholding and preview. Stop the spindle,
   clear dust with suitable extraction, and inspect the complete grooves without
   disturbing the blank. Check intended continuity and isolation between the four
   nets. Copper outside the isolation rings is waste copper and may remain.
4. Accept continuous separation with no bridges and intact pad/trace land. If
   isolation is incomplete, stop for a controlled depth/geometry revision and
   regenerate affected native paths and checks. Do not improvise a new zero or
   repeatedly deepen the whole program without inspecting the result.

## 3. Make holes, then separate with tabs

1. Preview program 50. Confirm T3, eight electrical holes, two mounting holes and
   final Z−1.65. Fit the 0.8 mm corn bit, set its tool length normally, and preserve
   the copper datum/map. The native Helix operations interpolate the small holes;
   the two mounting holes are full pockets, so they leave no loose central plugs.
2. Run the holes while the whole blank remains bonded. Stop the spindle, clean
   and inspect hole positions and exits/support as accessible. Do not enlarge or
   recut printed enclosure parts to compensate for a board problem.
3. Preview program 60. It uses the same T3 and does not require removing the stock
   or resetting a datum. The profile stays outside the finished 36 × 26 mm board.
   Accept two tab locations on its long edges before running.
4. Run program 60. The cutter reaches Z−1.65 around the outline and rises to Z−1.00
   over the tabs. The centerline spans 2.8 mm over each tab; after accounting for
   the 0.8 mm cutter, the retained substrate is **2 mm wide × 0.5 mm thick**.
   The final profile is exported once through its tag dressup, not repeated with
   the untagged base operation.
5. After M5 and the final retract, release the bond with the small PCB supported.
   Trim tabs off the machine, file only the PCB edges to the final outline, deburr
   both faces and clean away FR4 dust and adhesive. The stock perimeter needs no
   routine cutting. Inspect pads, holes and copper isolation before assembly.

Top coating, heat transfer, solder-mask removal and a second-side operation are
not part of this LP1 flow. The board can be assembled bare. Use a marker for wire
labels if desired; the package's diagrams preserve polarity and orientation.

## Carvera post and verification

All three files were posted from native FreeCAD operations with the pinned
[Makera/Carvera OEM post](../tools/post/makera_legacy_post.py), from
MakeraInc/CarveraProfiles commit `de08a657bdc9c230a094dbdba792acd70bfcdf32`, SHA-256
`a5a10005b6e40caf6563937c328f2e99da168805fc7f819948e72bf8c2c8b115`.
The native jobs identify `makera_legacy` and retain the post path/options.
The project exporter uses that exact module, with no IP/upload option.

The wrapper preserves OEM cutter motion, removes its empty `G4`, adds the existing
Carvera `G4 S2` spindle-start dwell, and removes a redundant `G21` after `M30`.
The selected preamble explicitly sets metric units and retracts to +15 mm before
M6; the ending is M5 / G0 Z15 / M30. It introduces no G28 homing, G53 machine move,
relative G91 motion or work-zero rewrite. NC tool changes are T2 for isolation and
T3 for holes/profile; the Air's actual tool-change handling still needs controller
preview acceptance.

Native save/reopen verifies every operation and both tabs. The independent
[posted-motion check](verification/led-keeper-lp1/cam-motion-checks.json) samples
arcs/helices, checks bounds/depths, retained-copper sweep, all ten final-depth holes,
hole-contained low-level helix return rapids, and tab plateaus. Feed-motion
estimates are about **1.44 / 5.39 / 2.71 minutes** for 10 / 50 / 60, excluding
rapids, acceleration, tool changes, probing, handling and inspection.

The [verification record](verification/led-keeper-lp1/README.md) separates these
digital checks from controller preview, machine cuts, actual holder clearance,
runout, soldering and final LED fit. Record those physical results there when run.
