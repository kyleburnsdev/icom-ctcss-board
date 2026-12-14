"""Finish LP1 with KiCad's native pcbnew API; see electronics/led-keeper-lp1/README.md.

Konnect owns project/schematic/library creation and initial footprint placement.
This bounded native fallback supplies offline net assignment/routing, thickness,
schematic UUID binding and enforced rule areas, unavailable through current IPC.
It never parses or rewrites KiCad serialization. The carrier is a native copy.
Run with the PCB editors closed. No existing enclosure source is modified.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.agent-scratch/led-keeper-lp1'
WORK.mkdir(parents=True, exist_ok=True)
os.environ['KICAD_CONFIG_HOME'] = str(WORK / 'kicad-config')
import pcbnew as pcb
import wx
app = wx.App(False)
wx.Log.SetActiveTarget(wx.LogStderr())

SOURCE = ROOT / 'electronics/led-keeper-lp1'
OUT = ROOT / 'manufacturing/led-keeper-lp1'
EVIDENCE = ROOT / 'docs/verification/led-keeper-lp1'
CFG = json.loads((SOURCE / 'interface.json').read_text())
BOARD = SOURCE / 'led-keeper-lp1.kicad_pcb'
mm = pcb.FromMM
point = lambda x, y: pcb.VECTOR2I(mm(x), mm(y))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
REMOVED = []  # Retain SWIG wrappers until native work finishes (KiCad 10.0.0).
LABELS = [('PTT',55,57),('BYP',81,57),('K-',53.4,66),('A+',58.7,63),
          ('K-',77.3,63),('A+',83.5,66),('PTT-',55,74),('PTT+',61,74),
          ('BYP-',75,74),('BYP+',81,74),('LP1',68,63)]


def normalize_libraries():
    """Native THT pad-stack normalization, in a separate process from board editing."""
    loaded = []
    for path in (SOURCE / 'LEDKeeper.pretty').glob('*.kicad_mod'):
        fp = pcb.FootprintLoad(str(path.parent), path.stem)
        loaded.append(fp)
        for pad in fp.Pads():
            if pad.GetAttribute() == pcb.PAD_ATTRIB_PTH:
                layers = pcb.LSET.AllCuMask()
                layers.AddLayer(pcb.B_Mask)
                pad.SetLayerSet(layers)
                pad.SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
                pad.SetKeepTopBottom(False)
        pcb.FootprintSave(str(path.parent), fp)
    print('Normalized library pad stacks through native FootprintSave.')


def refresh_libraries_from_board():
    """Persist native-normalized placed geometry at its library owner."""
    board = pcb.LoadBoard(str(BOARD))
    retained = []
    for ref in ['D1', 'J1', 'H1']:
        placed = next(f for f in board.GetFootprints() if f.GetReference() == ref)
        fp = pcb.Cast_to_FOOTPRINT(placed.Duplicate(False))
        retained.append(fp)
        fp.SetPosition(point(0, 0))
        fp.SetOrientationDegrees(0)
        fp.SetPath(pcb.KIID_PATH())
        fp.SetReference('REF**')
        fp.SetValue(fp.GetFPID().GetLibItemName())
        for pad in fp.Pads():
            pad.SetNetCode(0)
        pcb.FootprintSave(str(SOURCE / 'LEDKeeper.pretty'), fp)
    print('Saved normalized library owners from native footprint geometry.')


def copper_exclusion(board, x, y, radius, name, footprints=False):
    zone = pcb.ZONE(board)
    zone.SetIsRuleArea(True)
    zone.SetZoneName(name)
    layers = pcb.LSET()
    layers.AddLayer(pcb.F_Cu)
    layers.AddLayer(pcb.B_Cu)
    zone.SetLayerSet(layers)
    zone.SetDoNotAllowPads(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowFootprints(footprints)
    poly = zone.Outline()
    poly.NewOutline()
    # Circumscribed polygon: no chord cuts inside the stated clearance radius.
    r = radius / math.cos(math.pi / 64)
    for n in range(64):
        a = 2 * math.pi * n / 64
        poly.Append(mm(x + r * math.cos(a)), mm(y + r * math.sin(a)))
    board.Add(zone)


def outline(board, left, top, width, height, layer=pcb.Edge_Cuts):
    for a, b in [((left, top), (left + width, top)),
                 ((left + width, top), (left + width, top + height)),
                 ((left + width, top + height), (left, top + height)),
                 ((left, top + height), (left, top))]:
        line = pcb.PCB_SHAPE(board)
        line.SetShape(pcb.SHAPE_T_SEGMENT)
        line.SetLayer(layer)
        line.SetStart(point(*a))
        line.SetEnd(point(*b))
        line.SetWidth(mm(.05))
        board.Add(line)


def text(board, value, x, y, layer=pcb.B_SilkS, size=.9):
    t = pcb.PCB_TEXT(board)
    t.SetText(value)
    t.SetPosition(point(x, y))
    t.SetTextSize(point(size, size))
    t.SetTextThickness(mm(.15))
    t.SetLayer(layer)
    t.SetMirrored(layer == pcb.B_SilkS)
    board.Add(t)


def inventory(board):
    result = {'kicad': pcb.GetBuildVersion(),
              'thickness_mm': pcb.ToMM(board.GetDesignSettings().GetBoardThickness()),
              'footprints': {}, 'tracks': [], 'rule_areas': []}
    for f in board.GetFootprints():
        result['footprints'][f.GetReference()] = {
            'position': [pcb.ToMM(f.GetPosition().x), pcb.ToMM(f.GetPosition().y)],
            'uuid': f.m_Uuid.AsString(), 'schematic_path': f.GetPath().AsString(),
            'pads': [{'number': p.GetNumber(), 'net': p.GetNetname(),
                      'position': [pcb.ToMM(p.GetPosition().x), pcb.ToMM(p.GetPosition().y)],
                      'drill': pcb.ToMM(p.GetDrillSize().x),
                      'size': [pcb.ToMM(p.GetSize().x), pcb.ToMM(p.GetSize().y)],
                      'front_copper': p.IsOnLayer(pcb.F_Cu),
                      'bottom_copper': p.IsOnLayer(pcb.B_Cu),
                      'front_flash': p.FlashLayer(pcb.F_Cu),
                      'bottom_flash': p.FlashLayer(pcb.B_Cu),
                      'npth': p.GetAttribute() == pcb.PAD_ATTRIB_NPTH}
                     for p in f.Pads()]}
    for t in board.GetTracks():
        result['tracks'].append({'net': t.GetNetname(), 'layer': t.GetLayerName(),
                                 'width': pcb.ToMM(t.GetWidth()),
                                 'start': [pcb.ToMM(t.GetStart().x), pcb.ToMM(t.GetStart().y)],
                                 'end': [pcb.ToMM(t.GetEnd().x), pcb.ToMM(t.GetEnd().y)]})
    for z in board.Zones():
        result['rule_areas'].append({'name': z.GetZoneName(), 'rule_area': z.GetIsRuleArea(),
                                     'pads': z.GetDoNotAllowPads(),
                                     'tracks': z.GetDoNotAllowTracks(),
                                     'vias': z.GetDoNotAllowVias(),
                                     'zones': z.GetDoNotAllowZoneFills(),
                                     'footprints': z.GetDoNotAllowFootprints()})
    return result


def main():
    assert not list(SOURCE.glob('~*.lck')), 'Close the exact PCB editor before native editing.'
    shutil.copy2(BOARD, WORK / 'before-native.kicad_pcb')
    board = pcb.LoadBoard(str(BOARD))
    assert board is not None
    assert len(list(board.GetFootprints())) == 8
    # KiCad represents drilled electrical pads as spanning the copper stack.
    # Its native remove-unused-layers setting suppresses the unused F.Cu flash;
    # the physical Makera stock and exported manufacturing copper are B.Cu only.
    # The maintained script replaces only its own generated routing/areas/text.
    REMOVED.extend(list(board.GetTracks()) + list(board.Zones()))
    for item in REMOVED:
        board.Remove(item)
    for layer in [pcb.B_SilkS, pcb.F_SilkS, pcb.Dwgs_User]:
        board.RemoveAllItemsOnLayer(layer)
    board.GetDesignSettings().SetBoardThickness(mm(CFG['pcb_thickness']))
    title = board.GetTitleBlock()
    title.SetTitle('C1 keeper LED board - single-sided')
    title.SetRevision('LP1')
    title.SetComment(0, 'Makera single-sided 1.5 mm; copper on B.Cu only')
    title.SetComment(1, 'Retain original C1 printed keeper and M3 x 8 screws')
    board.SetTitleBlock(title)
    netlist = ET.parse(OUT / 'led-keeper-lp1.xml')
    components = {c.get('ref'): c for c in netlist.findall('./components/comp')}
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    for reference, f in footprints.items():
        c = components[reference]
        f.SetValue(c.findtext('value'))
        f.SetField('Description', c.findtext('description', ''))
        path = pcb.KIID_PATH()
        path.push_back(pcb.KIID(c.findtext('tstamps')))
        f.SetPath(path)
        f.Reference().SetVisible(False)
        f.Value().SetVisible(False)
        for pad in f.Pads():
            if pad.GetAttribute() == pcb.PAD_ATTRIB_PTH:
                pad.SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
                pad.SetKeepTopBottom(False)
    for node in netlist.findall('./nets/net'):
        name = node.get('name')
        net = board.FindNet(name)
        if not net or net.GetNetCode() < 1:
            net = pcb.NETINFO_ITEM(board, name)
            board.Add(net)
        for pin in node.findall('node'):
            pads = [p for p in footprints[pin.get('ref')].Pads() if p.GetNumber() == pin.get('pin')]
            assert len(pads) == 1
            pads[0].SetNet(net)
    for ref, xy in CFG['mount_centers'].items():
        copper_exclusion(board, 50 + xy[0], 50 + xy[1], 3.25, ref + '_screw_head_copper_clearance')
    routes = {
        '/PTT_K': [(53.73, 63), (53.73, 69.73), (55, 71)],
        '/PTT_A': [(56.27, 63), (61, 67.73), (61, 71)],
        '/BYP_K': [(79.73, 63), (75, 67.73), (75, 71)],
        '/BYP_A': [(82.27, 63), (82.27, 69.73), (81, 71)]}
    for name, pts in routes.items():
        for a, b in zip(pts, pts[1:]):
            track = pcb.PCB_TRACK(board)
            track.SetStart(point(*a))
            track.SetEnd(point(*b))
            track.SetLayer(pcb.B_Cu)
            track.SetWidth(mm(CFG['trace_width']))
            track.SetNet(board.FindNet(name))
            board.Add(track)
    for label, x, y in LABELS:
        text(board, label, x, y)
    # Rear wire-side orientation witness; asymmetric J1 position also checks mirroring.
    text(board, 'PANEL SIDE / NO COPPER', 68, 59, pcb.F_SilkS, .8)
    board.BuildConnectivity()
    pcb.SaveBoard(str(BOARD), board)
    reopened = pcb.LoadBoard(str(BOARD))
    reopened.BuildConnectivity()
    info = inventory(reopened)
    assert all(t['layer'] == 'B.Cu' for t in info['tracks'])
    assert all(not p['front_flash'] and p['bottom_flash'] for f in info['footprints'].values()
               for p in f['pads'] if p['net'])
    assert len(info['tracks']) == 8 and len(info['rule_areas']) == 2
    info['source_sha256'] = sha(BOARD)
    (EVIDENCE / 'native-board.json').write_text(json.dumps(info, indent=2) + '\n')

    # Full-size unseparated stock. Product rectangle is documentation/separation
    # geometry, not an internal Edge.Cuts void and not a permanent enclosure part.
    carrier = pcb.LoadBoard(str(BOARD))
    delta = point(57, 37)
    for item in list(carrier.GetFootprints()) + list(carrier.GetTracks()) + list(carrier.Zones()):
        item.Move(delta)
    # This KiCad 10.0.0 Python binding cannot iterate mixed board drawings.
    # Native layer deletion and explicit native reconstruction avoid serialization.
    for layer in [pcb.B_SilkS, pcb.F_SilkS, pcb.Dwgs_User, pcb.Edge_Cuts]:
        carrier.RemoveAllItemsOnLayer(layer)
    outline(carrier, 107, 87, 36, 26, pcb.Dwgs_User)
    outline(carrier, 50, 50, 150, 100)
    for label, x, y in LABELS:
        text(carrier, label, x + 57, y + 37)
    for i, (x, y, diameter) in enumerate(CFG['registration_holes_panel'], 1):
        cx, cy = x + 50, 150 - y
        f = pcb.FOOTPRINT(carrier)
        f.SetReference('P' + str(i))
        f.SetValue('SETUP_ONLY_REGISTRATION')
        f.Reference().SetVisible(False)
        f.Value().SetVisible(False)
        f.SetAttributes(pcb.FP_EXCLUDE_FROM_BOM | pcb.FP_EXCLUDE_FROM_POS_FILES)
        pad = pcb.PAD(f)
        pad.SetAttribute(pcb.PAD_ATTRIB_NPTH)
        pad.SetShape(pcb.PAD_SHAPE_CIRCLE)
        pad.SetDrillSize(point(diameter, diameter))
        pad.SetSize(point(diameter, diameter))
        hole_layers = pcb.LSET.AllCuMask()
        hole_layers.AddLayer(pcb.F_Mask)
        hole_layers.AddLayer(pcb.B_Mask)
        pad.SetLayerSet(hole_layers)
        f.Add(pad)
        carrier.Add(f)
        f.SetPosition(point(cx, cy))
        copper_exclusion(carrier, cx, cy, diameter / 2 + 1, 'P' + str(i) + '_registration', True)
        text(carrier, 'P' + str(i), cx, cy - 5, pcb.F_SilkS, 1)
    # Leave two 2 mm retention tabs on the long edges of final separation.
    for y in [87, 113]:
        text(carrier, 'TAB 2mm', 125, y + (-3 if y == 87 else 3), pcb.Dwgs_User, .9)
    text(carrier, 'LP1 - copper-up single setup / no jig', 125, 60, pcb.F_SilkS, 1.2)
    text(carrier, 'Product 36 x 26 - separate last; copper only on B.Cu', 125, 65, pcb.F_SilkS, 1)
    carrier_path = SOURCE / 'led-keeper-lp1-carrier.kicad_pcb'
    pcb.SaveBoard(str(carrier_path), carrier)
    info = inventory(pcb.LoadBoard(str(carrier_path)))
    assert len(info['rule_areas']) == 2 + len(CFG['registration_holes_panel'])
    info['source_sha256'] = sha(carrier_path)
    (EVIDENCE / 'native-carrier.json').write_text(json.dumps(info, indent=2) + '\n')
    print('Saved and reopened LP1 product and carrier; bottom copper only, four independent nets.')


if __name__ == '__main__':
    if '--normalize-library' in sys.argv:
        normalize_libraries()
    elif '--refresh-library-from-board' in sys.argv:
        refresh_libraries_from_board()
    else:
        main()
