# LP1 — two-LED board for the existing C1 keeper

Open [led-keeper-lp1.kicad_pro](led-keeper-lp1.kicad_pro) in KiCad 10. The
[fabrication and assembly guide](../../docs/led-keeper-lp1-guide.md) is the
operator handoff; [manufacturing files](../../manufacturing/led-keeper-lp1/README.md)
include a full-size carrier and a 1:1 paper fit template.

The **36 × 26 × 1.5 mm** board mounts against the back of the **unchanged printed
C1 LED keeper**, using its existing two M3 × 8 screws. The existing keeper remains
between PCB and panel. It retains the LED bodies; the PCB separates their leads
and provides four wire solder pads. Nothing in the enclosure needs reprinting,
drilling or filing. LED spacing is 26 mm; screw spacing is 16 mm.

![Copper side viewed from inside the enclosure](../../docs/images/led-keeper-lp1/solder-side.png)

## Electrical interface

| Item | Function | Main-board connection |
| --- | --- | --- |
| D1 | Existing red PTT indicator, two-lead 5 mm LED | J1 → anode; J2 → cathode |
| D2 | Existing green bypass indicator, two-lead 5 mm LED | J3 → anode; J4 → cathode |
| J1 / PTT+ | Red wire solder pad | J6-1, current-limited PTT anode |
| J2 / PTT− | Black wire solder pad | J6-2, GND |
| J3 / BYP+ | Green wire solder pad | J6-3, current-limited bypass anode |
| J4 / BYP− | Black wire solder pad | J6-4, GND |

J1–J4 are bare solder pads, **not purchased connectors**. The four nets stay
separate on this board; their two cathodes connect to GND through the existing
harness. Main-board R6/R7 retain current limiting. Do not power this board from
an unrestricted voltage source. Square LED pad 1 is K; round pad 2 is A.

The stocked assortment has no manufacturer/MPN or detailed lead drawing. LP1
therefore specifies its physical acceptance envelope explicitly: two leads on
2.54 mm centers, leads fitting 1.0 mm holes and the keeper's 4.5 mm passages,
5 mm lens fitting the existing panel, and at least 9 mm usable lead length behind
the body. Native clearance checked a 0.8 mm diameter lead envelope. Use the
identified existing LED style, with long leads; identify A/K by diode test rather
than trimmed lead length. This is a fit requirement, not an invented datasheet.

| Physical lead, identified before trimming | Device:LED symbol | LP1 footprint pad | XY relative to body center, panel-facing view |
| --- | --- | --- | --- |
| Cathode K, confirmed by meter/body mark | Pin 1 / K / passive | Square pad 1 | (−1.27, 0) mm |
| Anode A, confirmed by meter | Pin 2 / A / passive | Round pad 2 | (+1.27, 0) mm |

Each LED has two physical leads, two symbol pins and two electrical pads. The
two M3 holes are separate mechanical NPTHs, not electrical pins. The footprint's
lead numbering belongs to this board's explicit A/K mapping; no undocumented
manufacturer lead number is assumed.

## Design sources and native operations

- [interface.json](interface.json) records product/fixture coordinates, source
  authority, hardware stack and selected process allowances.
- [LEDKeeper.pretty](LEDKeeper.pretty/) and [fp-lib-table](fp-lib-table) provide
  project-local footprints. They use a **centered LED datum**, unlike the stock
  KiCad LED footprint whose origin is its first lead.
- [led-keeper-lp1-carrier.kicad_pcb](led-keeper-lp1-carrier.kicad_pcb) is the
  150 × 100 mm copper-up stock layout, with no jig or registration holes. Its
  inner rectangle is on `Dwgs.User`: the product stays bonded until final
  profiling with two holding tabs. The product source alone has the finished
  36 × 26 mm `Edge.Cuts` outline.

Konnect created the project, schematic, initial footprint libraries/placement,
outline and project rules. No editor endpoint was configured. Native `pcbnew`
was used for unavailable offline net assignment/routing, board thickness,
schematic UUID binding, unconnected pad-layer removal, keepouts and carrier copy.
Konnect then ran saved-file ERC/DRC and native exports. No KiCad serialized source
was patched, and no existing project source was modified.

KiCad models through-hole pads across its logical two-layer stack. Native
**remove unused layers, do not keep end layers** suppresses their F.Cu flashes.
An independent F.Cu export contains **zero objects**. B.Cu is the only physical
copper layer; all eight electrical pads have bottom copper. There are no vias,
top traces, jumpers, pours or front-side electrical solder joints.

The schematic and PCB are the editable design authorities. For a deliberate
revision, edit in KiCad/Konnect, then export a fresh XML netlist before running
the bounded [native finisher](../../tools/finish-led-keeper-pcb.py). That helper
owns the LP1 routing/labels/keepouts and rebuilds the carrier; it is not a generic
schematic or arbitrary-layout regenerator. Run only with these PCB editors closed:

```powershell
& 'C:/Program Files/KiCad/10.0/bin/python.exe' tools/finish-led-keeper-pcb.py
```

Its optional `--refresh-library-from-board` action normalizes the project-local
library owners after a deliberate native footprint revision; rerun DRC afterward.
The unused-layer settings must stay consistent in placed and library copies.

Read-only [mechanical check](../../tools/check-led-keeper-fit.py) runs with
FreeCADCmd 1.1 and reads the saved C1 source without saving it. It produces a
derived two-solid STEP reference, not an editable replacement enclosure.
[Export verification and illustrations](../../tools/verify-render-led-keeper.py)
use Python 3.12 with matplotlib 3.11.2, shapely 2.2.0, gerbonara 1.6.3 and
reportlab 5.1.3. Install these in a local virtual environment; no final file
depends on the task's scratch environment.

See [verification](../../docs/verification/led-keeper-lp1/README.md) for the exact
scope: digital design and fit checks passed; physical assembly/milling remain
pending. [Editable FreeCAD CAM and Carvera-posted NC](../../docs/led-keeper-lp1-cam-guide.md)
now cover the user's single-setup, no-jig workflow.
