"""Read-only check of LP1 against saved native C1; run with FreeCADCmd 1.1.

Produces a derived STEP fit reference and JSON evidence. It does not save or
modify the C1 document, and does not operate on an interactive FreeCAD instance.
"""
from pathlib import Path
import hashlib
import json
import math
import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'electronics/led-keeper-lp1/interface.json').read_text())
EVIDENCE = ROOT / 'docs/verification/led-keeper-lp1'
CAD = ROOT / CFG['native_c1']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = sha(CAD)
doc = App.openDocument(str(CAD))
keeper = doc.getObject('LedKeeper')
panel = doc.getObject('ControlPanel')
local_keeper = keeper.Shape.copy()
local_keeper.Placement = keeper.Placement.inverse().multiply(local_keeper.Placement)
board = Part.makeBox(36,26,1.5,App.Vector(101,61,-10))
holes = []
native = json.loads((EVIDENCE / 'native-board.json').read_text())
for ref, f in native['footprints'].items():
    for p in f['pads']:
        x,y = p['position']
        x,y = x+51,137-y
        radius = p['drill']/2
        holes.append((ref,p['number'],x,y,p['drill']))
        board = board.cut(Part.makeCylinder(radius,3,App.Vector(x,y,-10.5)))
assert board.isValid() and len(board.Solids)==1
installed = board.copy()
installed.Placement = keeper.Placement.multiply(installed.Placement)
report = {'source':'FreeCAD 1.1 saved native C1 and native KiCad pad readback',
          'c1_sha256':before,'pcb_sha256':native['source_sha256'],
          'board_size_mm':[36,26,1.5], 'holes_c1_panel_local':holes,
          'keeper_intersection_mm3':installed.common(keeper.Shape).Volume,
          'panel_intersection_mm3':installed.common(panel.Shape).Volume,
          'keeper_contact_distance_mm':installed.distToShape(keeper.Shape)[0],
          'lead_passage_checks':[], 'mount_checks':[],
          'screw_engagement_mm':8-3-1.5,
          'led_body_to_board_mm':6.9,
          'physical_fit':'pending'}
for ref, xy in CFG['led_centers'].items():
    cx,cy=xy[0]+101,87-xy[1]
    lead_envelopes=[]
    for offset in [-1.27,1.27]:
        # 0.8 mm diameter selected acceptance envelope for the stocked LED leads.
        sh=Part.makeCylinder(.4,6.9,App.Vector(cx+offset,cy,-8.5))
        sh.Placement=keeper.Placement.multiply(sh.Placement)
        common=sh.common(keeper.Shape).Volume
        assert common<1e-6
        lead_envelopes.append(common)
    report['lead_passage_checks'].append({'ref':ref,'center':[cx,cy],
        'pitch_mm':2.54,'lead_diameter_envelope_mm':.8,
        'keeper_intersections_mm3':lead_envelopes})
for ref,xy in CFG['mount_centers'].items():
    cx,cy=xy[0]+101,87-xy[1]
    cylinder=Part.makeCylinder(1.5,8,App.Vector(cx,cy,-10))
    cylinder.Placement=keeper.Placement.multiply(cylinder.Placement)
    common=cylinder.common(keeper.Shape).Volume+cylinder.common(installed).Volume
    assert common<1e-6
    report['mount_checks'].append({'ref':ref,'center':[cx,cy],
        'M3_shank_intersection_mm3':common})
assert report['keeper_intersection_mm3']<1e-6 and report['panel_intersection_mm3']<1e-6
assert report['keeper_contact_distance_mm']<1e-6
# Include the nearby PCB/cover/reference envelopes without claiming detailed cables.
report['other_installed_intersections_mm3']={}
for obj in doc.Objects:
    if obj.Name in ['Base','SlidingCover','MainPcbReference','RearDisplayPcbReference','RearDisplayBezelReference']:
        if hasattr(obj,'Shape'):
            volume=installed.common(obj.Shape).Volume
            report['other_installed_intersections_mm3'][obj.Name]=volume
            assert volume<1e-6,(obj.Name,volume)
review=App.newDocument('LP1FitReference')
for name, shape in [('ExistingC1Keeper',keeper.Shape),('LP1BoardInstalled',installed)]:
    obj=review.addObject('PartDesign::Feature',name)
    obj.Label=name+' (derived reference; PCB editable in KiCad)'
    obj.Shape=shape
review.recompute()
Part.export(review.Objects,str(ROOT/'manufacturing/led-keeper-lp1/keeper-and-board-fit.step'))
App.closeDocument(review.Name)
App.closeDocument(doc.Name)
assert sha(CAD)==before
report['existing_c1_file_unchanged']=True
(EVIDENCE/'mechanical-fit.json').write_text(json.dumps(report,indent=2)+'\n')
print('LP1 native fit: zero PCB/keeper/panel interference; hole and lead clearance passed.')
