# LP1 verification — digital design handoff

Revision LP1 fits the user's photographed compact C1 enclosure. It retains every
printed part and uses the existing keeper and two M3 × 8 screws. Operator guide:
[led-keeper-lp1-guide.md](../../led-keeper-lp1-guide.md).

| Evidence | Result / scope |
| --- | --- |
| [erc.json](erc.json) | Saved schematic, KiCad 10.0.0: zero errors/warnings |
| [drc-product.json](drc-product.json) | Saved finished PCB: zero errors/warnings, zero unrouted items, complete schematic parity |
| [drc-carrier.json](drc-carrier.json) | Zero geometry findings; CLI refill checked. Separate schematic parity unavailable because carrier has no separate schematic |
| [native-board.json](native-board.json) | Native saved/reopened pad/track/net/UUID/thickness/keepout inventory |
| [native-carrier.json](native-carrier.json) | Native carrier inventory, including zero jig/registration holes and two screw-head copper exclusions |
| [export-checks.json](export-checks.json) | Actual Gerber/Excellon: four separate connected nets, 0.74 mm minimum gap, all pad flashes/drills match native geometry, closed four-segment outlines, screw copper clearances |
| [mechanical-fit.json](mechanical-fit.json) | Read-only FreeCAD 1.1 saved C1: zero keeper/panel/base/cover interference, keeper contact, clear lead/shank paths; C1 source unchanged |
| [inventory-preflight.json](inventory-preflight.json) | Not passed: missing matching blank entry, unknown counts and incomplete machine capabilities. User's subsequent Makera stock selection is recorded in the design interface and guide |
| [package.json](package.json) | Final source/export/guide identities, link checks and acceptance scope |

The carrier's electrical product is checked against the product source by exact
UUIDs and net/pad identities translated by (+57,+37) mm. This supplies the
carrier-equivalence check; it does not turn unavailable separate-schematic parity
into a claimed CLI pass. Two mounting screw keepouts stay at board level; they
survive footprint refresh. No poured copper exists; CLI refill cannot introduce it.

The native API fallback was necessary for absent offline net/routing, thickness,
UUID binding, pad-layer-removal and rule-area writers. A clean new project had no
live editor endpoint or unsaved work. Konnect handled supported construction,
ERC/DRC and exports. KiCad native load/object/save preserved all source graphs.
Initial footprint-layer normalization warnings were resolved at the library owner;
the current DRC reports above are the final state.

All delivered drawings were inspected, including native schematic, actual Gerber
copper in rear view, mount layout, installed section, carrier and rendered PDF.
Gerbonara emits a harmless parser warning for KiCad's `G90` placement in its drill
header; all coordinates/tools are read and independently reconciled to native pads.

**Not performed:** LP1 machining, actual LED/keeper/PCB assembly, solder heat trial,
powered indicator checks or controller preview. The installed Robust bridge was
restored through its local XML-RPC endpoint and used to produce the native CAM.
Carvera-posted review NC is supplied for the user's no-jig, single-setup workflow. Existing unrelated firmware
and wiring-guide changes were preserved separately from the LP1 package.

## FreeCAD CAM / Carvera post

- [cam-reopen.json](cam-reopen.json): saved FreeCAD 1.1.1 source, three native
  jobs, five active/dressed operation paths and two holding tabs. The profile
  base is consumed by the dressup, not exported a second time.
- [cam-post.json](cam-post.json): pinned OEM Carvera post identity, exact options,
  saved source and NC file hashes.
- [cam-motion-checks.json](cam-motion-checks.json): independently parsed posted
  bounds/depths, arcs/helices, copper-safe isolation, ten final-depth holes,
  hole-contained helix return rapids, and two 2 mm × 0.5 mm retained tabs.
- [Posted-motion view](../../images/led-keeper-lp1/cam-posted-motion.png): actual
  NC toolpaths, visually reviewed against native copper and the product outline.

The stock remains copper-up; original G54 copper-surface Z0/map and lower-left
blank XY0 are retained for all programs. No jig, registration holes or physical
flip. See the [CAM operator guide](../../led-keeper-lp1-cam-guide.md).
