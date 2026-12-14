# LP1 — C1 keeper LED PCB and Carvera CAM

Start with the **[Carvera machining guide](../../docs/led-keeper-lp1-cam-guide.md)**,
then the **[assembly guide](../../docs/led-keeper-lp1-guide.md)**.
The selected Makera single-sided blank stays copper-up on sacrificial backing.
**No jig, registration holes, pins or physical flip.** Existing enclosure prints
and two M3 × 8 keeper screws are retained.

| File / folder | Purpose |
| --- | --- |
| [Native KiCad project](../../electronics/led-keeper-lp1/led-keeper-lp1.kicad_pro) | Editable finished PCB, schematic and local libraries |
| [Stock layout](../../electronics/led-keeper-lp1/led-keeper-lp1-carrier.kicad_pcb) | Whole 150 × 100 mm blank and product location; ten product holes only |
| [FreeCAD CAM](../../mechanical/pcb/led-keeper-lp1-cam.FCStd) | Three native editable jobs, tool controllers, geometry and tab dressup |
| [10 copper isolation](review-nc/10-copper-isolation.nc) | T2 Makera 30° metal V-bit / 0.2 mm tip; first program |
| [50 component/mount holes](review-nc/50-component-and-mount-holes.nc) | T3 0.8 mm corn bit; eight electrical and two mounting holes |
| [60 tabbed separation](review-nc/60-tabbed-separation.nc) | Same T3; retain two 2 × 0.5 mm tabs and trim after release |
| [single-setup-stock/](single-setup-stock/) | Native unmirrored blank copper/drill/separation artwork for this CAM |
| [product/](product/) | Finished 36 × 26 mm board artwork/drills |
| [1:1 paper fit template](lp1-fit-template.pdf) | Print at Actual size to check keeper alignment before making a PCB |
| [keeper-and-board-fit.step](keeper-and-board-fit.step) | Derived keeper/PCB assembly reference; existing C1 source unchanged |
| [Connectivity XML](led-keeper-lp1.xml) / [netlist](led-keeper-lp1.net) | Native exported electrical connections |
| [Verification](../../docs/verification/led-keeper-lp1/README.md) | ERC/DRC, native fit, CAM reopen, posted-motion and package evidence |

The post is the pinned **OEM MakeraInc/CarveraProfiles**
[makera_legacy_post.py](../../tools/post/makera_legacy_post.py), SHA-256
`a5a10005b6e40caf6563937c328f2e99da168805fc7f819948e72bf8c2c8b115`.
The guide explains the preamble, spindle-start dwell and clean M30 ending.
**NC remains review output until controller preview, workholding and physical
process acceptance.** No machine operation or upload was performed.

Physical copper is B.Cu only. The native exports are unmirrored; the CAM input
preparer applies the copper-up face mapping once. Do not mill a PNG or mirror
the posted NC. `PTH.drl` is KiCad's electrical-hole class: the eight electrical
holes are physically **unplated** on this local single-sided board, with solder
only on the copper face. `NPTH.drl` contains the two M3 clearance holes only.

Stock `Edge_Cuts.gm1` is the blank boundary, not a routine perimeter cut.
`User_Drawings.gbr` identifies the final product rectangle. Program 60 performs
its compensated profile with native holding tabs; keep the stock bonded through
all three programs. All use the same lower-left copper-up blank XY0 and original
copper-surface Z0/map. No separate floor datum or jig offset is used.
