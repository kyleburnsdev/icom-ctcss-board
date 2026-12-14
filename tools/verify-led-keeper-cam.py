"""Independently inspect Carvera-posted LP1 paths and draw operator motion views.

Uses the project's established modal/arc NC parser and exact Gerber-derived
copper. Python 3.12, gerbonara, shapely, matplotlib. Does not operate a machine.
"""
from pathlib import Path
import hashlib,importlib.util,json,math,re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union

R=Path(__file__).resolve().parents[1]
O=R/'manufacturing/led-keeper-lp1'
E=R/'docs/verification/led-keeper-lp1'
I=R/'docs/images/led-keeper-lp1'


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m


def main():
    geometry=module('lp1_geometry',R/'tools/prepare-led-keeper-cam.py')
    parser=module('pcb_nc_parser',R/'tools/verify-pcb-cam.py')
    data=json.loads((O/'cam-inputs.json').read_text())
    post=json.loads((E/'cam-post.json').read_text())
    reopened=json.loads((E/'cam-reopen.json').read_text())
    assert post['native_source_sha256']==reopened['source_sha256']==hashlib.sha256((R/'mechanical/pcb/led-keeper-lp1-cam.FCStd').read_bytes()).hexdigest()
    copper=geometry.copper_geometry(O/'single-setup-stock/led-keeper-lp1-carrier-B_Cu.gbl')
    result={'scope':'Native reopen and posted Carvera NC; ideal cutter sweep and nominal stock/backing. No machine, actual holder, runout or controller preview.',
            'post_sha256':post['post_sha256'],'native_cam_sha256':post['native_source_sha256'],
            'no_jig':True,'physical_flip':False,'registration_holes':0,'files':{}}
    parsed={}
    for filename,item in post['files'].items():
        path=O/'review-nc'/filename;text=path.read_text()
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
        executable=[re.sub(r'\([^)]*\)','',line).strip() for line in text.splitlines()]
        executable=[line for line in executable if line]
        assert executable[-1]=='M30'
        assert all(word in text for word in ['G90 G94','G17','G54','G21','G4 S2'])
        assert not re.search(r'\bG(?:28|53|91|92|10)(?:\s|$)', '\n'.join(executable))
        assert executable.index('G21')<executable.index('G0 Z15')
        assert next(i for i,l in enumerate(executable) if l.startswith('M6'))>executable.index('G0 Z15')
        moves,changes=parser.parse(path)
        assert changes==([2] if filename.startswith('10') else [3])
        points=[p for m in moves for p in m['points']]
        bounds={a:[min(p[i] for p in points),max(p[i] for p in points)] for i,a in enumerate('XYZ')}
        assert bounds['X'][0]>=0 and bounds['X'][1]<=150 and bounds['Y'][0]>=0 and bounds['Y'][1]<=100
        assert bounds['Z'][1]<=15.0001 and abs(bounds['Z'][0]-(-.1 if filename.startswith('10') else -1.65))<1e-5
        for move in moves:
            if move['code']==0 and any(p[2]<-.0001 for p in move['points']):
                xy_motion=math.hypot(move['points'][-1][0]-move['points'][0][0],move['points'][-1][1]-move['points'][0][1])
                if xy_motion>1e-6:
                    # FreeCAD Helix returns from the finished wall to the cleared
                    # bore center at final Z before retracting. It must remain
                    # entirely inside that already-cleared hole, not cross stock.
                    assert filename.startswith('50'),(filename,move)
                    envelope=LineString([(x,y) for x,y,z in move['points']]).buffer(.4,quad_segs=48)
                    assert any(envelope.difference(Point(h['x'],h['y']).buffer(h['diameter']/2+.005,quad_segs=64)).area<1e-8 for h in data['holes']),(filename,move)
        record={'sha256':item['sha256'],'bounds_mm':bounds,'tool_changes':changes,
                'motion_count':len(moves),'metric_absolute_G54':True,
                'clearance_before_tool_change_mm':15,'spindle_rpm':12000,'ending':'M5 / G0 Z15 / M30',
                'feed_motion_minutes_estimate':sum(sum(math.dist(a,b) for a,b in zip(m['points'],m['points'][1:]))/m['feed'] for m in moves if m['code']!=0 and m['feed'])}
        cuts=[LineString([(x,y) for x,y,z in m['points']]) for m in moves
              if m['code']!=0 and any(z<-.0001 for x,y,z in m['points'])
              and len(set((x,y) for x,y,z in m['points']))>1]
        if filename.startswith('10'):
            sweep=unary_union([line.buffer(geometry.RADIUS,quad_segs=32) for line in cuts])
            overlap=sweep.intersection(copper).area
            assert overlap<1e-6,overlap
            record['posted_cutter_overlap_with_retained_copper_mm2']=overlap
        elif filename.startswith('50'):
            allowed=unary_union([Point(h['x'],h['y']).buffer(h['diameter']/2+.005,quad_segs=64) for h in data['holes']])
            sweep=unary_union([line.buffer(.4,quad_segs=32) for line in cuts])
            assert sweep.difference(allowed).area<1e-5,sweep.difference(allowed).area
            for h in data['holes']:
                deep=[LineString([(x,y) for x,y,z in m['points']]) for m in moves
                      if m['code']!=0 and any(z<=-1.6499 for x,y,z in m['points'])
                      and all(math.hypot(x-h['x'],y-h['y'])<h['diameter']/2+.001 for x,y,z in m['points'])]
                assert deep,h
            record['all_10_holes_reached_final_depth']=True
            record['cutter_sweep_outside_hole_allowance_mm2']=sweep.difference(allowed).area
        else:
            tab_moves=[m for m in moves if m['code']==1 and abs(m['points'][0][2]+1)<1e-5
                       and abs(m['points'][-1][2]+1)<1e-5 and math.dist(m['points'][0],m['points'][-1])>2]
            assert {round(m['points'][0][1],3) for m in tab_moves}=={36.6,63.4}
            assert all(abs(abs(m['points'][-1][0]-m['points'][0][0])-2.8)<1e-5 for m in tab_moves)
            record['tabs']={'count':2,'retained_width_mm':2,'retained_substrate_mm':.5,
                             'cutter_center_plateau_span_mm':2.8,'plateau_Z_mm':-1}
            record['base_profile_exported_twice']=False
            assert text.count('(begin operation: RetainTwoTabs)')==1
            assert '(begin operation: ProfileFinishedBoard)' not in text
        result['files'][filename]=record;parsed[filename]=moves
    # Three readable motion panels from the actual posted NC, with retained copper context.
    fig,axes=plt.subplots(1,3,figsize=(17,6))
    for ax,(filename,moves),title in zip(axes,parsed.items(),['10 - copper isolation','50 - eight electrical + two mount holes','60 - outside profile + two tabs']):
        ax.add_patch(Rectangle((57,37),36,26,fc='#eee2c7',ec='#888',lw=1))
        for shape in copper.geoms:
            x,y=shape.exterior.xy;ax.fill(x,y,color='#b6b6ab',alpha=.65)
        for m in moves:
            if m['code']==0 or not any(p[2]<0 for p in m['points']):continue
            x,y,z=zip(*m['points'])
            ax.plot(x,y,color='#b34838' if filename.startswith('10') else '#236a97',lw=.65)
        if filename.startswith('60'):
            for y in [37,63]:ax.plot([74,76],[y,y],color='#de8e1c',lw=5)
        ax.set_xlim(54,96);ax.set_ylim(34,66);ax.set_aspect('equal');ax.set_title(title,fontsize=12)
        ax.set_xlabel('Copper-up work X, mm');ax.set_ylabel('Work Y, mm');ax.grid(alpha=.15)
    fig.suptitle('LP1 — actual Carvera-posted motion / same copper-up bond, XY0 and copper Z0\nNo jig, registration holes or physical flip; orange = retained tabs',fontsize=15)
    fig.tight_layout();fig.savefig(I/'cam-posted-motion.png',dpi=160);plt.close(fig)
    result['ideal_backing_remaining_below_final_cut_mm']=3-.15
    result['physical_acceptance']='Controller preview, actual workholding/holder clearance, runout, isolation and fit remain pending.'
    (E/'cam-motion-checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print('LP1 posted Carvera NC passed: copper sweep clear, 10 holes, two 2 x 0.5 mm tabs; no jig/flip.')


if __name__=='__main__':main()
