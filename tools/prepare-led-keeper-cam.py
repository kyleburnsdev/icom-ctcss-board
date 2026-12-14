"""Prepare LP1 single-setup CAM geometry from native Gerber/drill exports.

Python 3.12; gerbonara and shapely. No KiCad source serialization is edited.
Native F-side coordinates map once to the copper-up work frame; no jig or flip.
"""
from pathlib import Path
import hashlib,json,math,warnings
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from shapely.affinity import affine_transform

R=Path(__file__).resolve().parents[1]
O=R/'manufacturing/led-keeper-lp1'
S=O/'single-setup-stock'
ERROR=.002
TIP=.2
ANGLE=30
DEPTH=.1
OFFSET=.20
RADIUS=(TIP+2*DEPTH*math.tan(math.radians(ANGLE/2)))/2


def work(x,y):
    # Native Gerber X=KiCad X; Gerber Y=-KiCad Y. Copper-up mirror once.
    return 200-x,150+y


def copper_geometry(path):
    shapes=[]
    for obj in GerberFile.open(path).objects:
        for primitive in obj.to_primitives(unit=MM):
            assert primitive.polarity_dark
            ring=primitive.to_arc_poly().approximate_arcs(max_error=ERROR).outline
            shapes.append(Polygon([work(x,y) for x,y in ring]))
    return unary_union(shapes)


def boundaries(shape):
    parts=list(shape.geoms) if shape.geom_type=='MultiPolygon' else [shape]
    return [list(r.coords) for p in parts for r in [p.exterior,*p.interiors]]


def main():
    cu=copper_geometry(S/'led-keeper-lp1-carrier-B_Cu.gbl')
    isolation=cu.buffer(OFFSET,quad_segs=32)
    lines=boundaries(isolation)
    swept=unary_union([LineString(line).buffer(RADIUS,quad_segs=32) for line in lines])
    overlap=swept.intersection(cu).area
    assert overlap<1e-8
    holes=[]
    for kind in ['PTH','NPTH']:
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',message='.*G90 header statement found.*')
            drill=ExcellonFile.open(S/f'led-keeper-lp1-carrier-{kind}.drl')
        for obj in drill.objects:
            x,y=work(obj.x,obj.y)
            holes.append({'x':x,'y':y,'diameter':obj.aperture.diameter,
                          'purpose':'electrical' if kind=='PTH' else 'M3 mounting'})
    assert len(holes)==10 and sorted(h['diameter'] for h in holes)==[1]*4+[1.2]*4+[3.4]*2
    # Exact translated circuit positions: copper-up J1 is (82,42), J2 (88,42).
    flashes={tuple(obj.attrs['.P']):work(obj.x,obj.y) for obj in GerberFile.open(S/'led-keeper-lp1-carrier-B_Cu.gbl').objects if '.P' in obj.attrs}
    assert flashes[('J1','1')]==(82.,42.) and flashes[('J2','1')]==(88.,42.)
    data={'revision':'LP1 single setup, no jig','stock_mm':[150,100,1.5],
          'work_frame':'copper-up blank lower-left XY0; original exposed copper Z0 for every job',
          'physical_flip':False,'registration_holes':0,
          'transform':'CAM x=200-GerberX; CAM y=150+GerberY; applied here once',
          'settings':{'tip_mm':TIP,'included_angle_deg':ANGLE,'depth_mm':DEPTH,
                      'effective_cut_width_mm':2*RADIUS,'isolation_offset_mm':OFFSET,
                      'curve_error_mm':ERROR,'breakthrough_mm':.15,
                      'required_sacrificial_backing_min_mm':3,
                      'tab_width_mm':2,'tab_height_mm':.5,
                      'isolation_feed_mm_min':100,'isolation_plunge_mm_min':30,
                      'corn_feed_mm_min':300,'corn_plunge_mm_min':50,'rpm':12000},
          'isolation_centerlines':lines,'holes':holes,
          'product_bounds_work_mm':[57,37,93,63],
          'tag_centers_work_mm':[[75,37],[75,63]],
          'native_geometry_check':{'ideal_isolation_copper_overlap_mm2':overlap,
                                   'isolation_loops':len(lines),'J1_work_mm':flashes[('J1','1')],'J2_work_mm':flashes[('J2','1')]},
          'source_sha256':{p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(S.iterdir()) if p.is_file()}}
    (O/'cam-inputs.json').write_text(json.dumps(data,indent=2)+'\n')
    print(f'LP1: {len(lines)} isolation loops, 10 holes, no registration; ideal copper overlap {overlap:.3g} mm².')


if __name__=='__main__':main()
