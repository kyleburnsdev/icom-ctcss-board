"""Check native LP1 exports and draw its operator views.

Python 3.12; matplotlib, shapely, gerbonara and reportlab. All board geometry
comes from native KiCad readback or parsed native Gerber/Excellon exports.
"""
from pathlib import Path
import hashlib
import itertools
import json
import math
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from gerbonara import GerberFile, ExcellonFile
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

R = Path(__file__).resolve().parents[1]
S = R/'electronics/led-keeper-lp1'
O = R/'manufacturing/led-keeper-lp1'
E = R/'docs/verification/led-keeper-lp1'
I = R/'docs/images/led-keeper-lp1'
C = json.loads((S/'interface.json').read_text())
N = json.loads((E/'native-board.json').read_text())
P = json.loads((E/'native-carrier.json').read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert N['source_sha256'] == sha(S/'led-keeper-lp1.kicad_pcb')
assert P['source_sha256'] == sha(S/'led-keeper-lp1-carrier.kicad_pcb')


def primitive_shape(p):
    t = type(p).__name__
    if t == 'Circle':
        return Point(p.x,p.y).buffer(p.r,quad_segs=48)
    if t == 'Rectangle':
        assert p.rotation == 0
        return box(p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2)
    if t == 'Line':
        return LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2,quad_segs=48)
    raise ValueError(t)


def drills(path):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='.*G90 header statement found.*')
        data=ExcellonFile.open(path)
    return [(o.x,o.y,o.aperture.diameter) for o in data.objects]


def plot_shape(ax, shape, color):
    for g in ([shape] if shape.geom_type=='Polygon' else shape.geoms):
        x,y=g.exterior.xy
        ax.fill(x,y,color=color,zorder=2)


checks={'revision':'LP1','gerber_parser':'gerbonara 1.6.3',
        'scope':'Export geometry/connectivity and saved native identities; no machine or physical test.',
        'product':{},'carrier':{}}
front_plot=E/'front-copper-empty.gtl'
if front_plot.exists():
    assert len(GerberFile.open(front_plot).objects)==0
    checks['front_copper_check']={'objects':0,'sha256':sha(front_plot)}
net_shapes={}
for directory,stem,native,key in [('product','led-keeper-lp1',N,'product'),
                                  ('single-setup-stock','led-keeper-lp1-carrier',P,'carrier')]:
    folder=O/directory
    g=GerberFile.open(folder/(stem+'-B_Cu.gbl'))
    groups={}
    flash_positions={}
    for obj in g.objects:
        net=obj.attrs.get('.N',('unknown',))[0]
        groups.setdefault(net,[]).extend(primitive_shape(p) for p in obj.to_primitives())
        if '.P' in obj.attrs:
            flash_positions[tuple(obj.attrs['.P'])]=(obj.x,-obj.y)
    merged={net:unary_union(geometry) for net,geometry in groups.items()}
    assert len(g.objects)==16 and len(merged)==4
    assert all(geometry.geom_type=='Polygon' for geometry in merged.values())
    gaps={a+' : '+b:merged[a].distance(merged[b]) for a,b in itertools.combinations(merged,2)}
    assert min(gaps.values()) >= .5-1e-5
    expected={(ref,p['number']):tuple(p['position']) for ref,f in native['footprints'].items()
              for p in f['pads'] if p['net']}
    assert flash_positions==expected
    dh=drills(folder/(stem+'-PTH.drl'))+drills(folder/(stem+'-NPTH.drl'))
    expected_holes=sorted((round(p['position'][0],6),round(-p['position'][1],6),p['drill'])
        for f in native['footprints'].values() for p in f['pads'])
    assert sorted((round(x,6),round(y,6),d) for x,y,d in dh)==expected_holes
    assert len(dh)==10
    outline=GerberFile.open(folder/(stem+'-Edge_Cuts.gm1'))
    assert len(outline.objects)==4
    endpoints=[((o.x1,o.y1),(o.x2,o.y2)) for o in outline.objects]
    assert all(sum(point in pair for pair in endpoints)==2 for pair in endpoints for point in pair)
    # Copper stays outside M3 head clearances; fixture holes additionally enforce pads/tracks/zones.
    for ref,f in native['footprints'].items():
        if ref.startswith(('H','P')):
            x,y=f['position']
            radius=3.25 if ref.startswith('H') else f['pads'][0]['drill']/2+1
            assert all(not shape.intersects(Point(x,-y).buffer(radius-.0001)) for shape in merged.values())
    checks[key]={'copper_objects':len(g.objects),'independent_connected_nets':4,
                 'minimum_exported_copper_gap_mm':min(gaps.values()),
                 'drill_count':len(dh),'pad_flash_to_native_match':True,
                 'drill_to_native_match':True,'closed_outline_segments':4,
                 'screw_copper_exclusions':True,'registration_holes':0}
    if key=='product':net_shapes=merged

# Prove carrier electrical geometry is an exact translated instance, not another circuit.
for ref,f in N['footprints'].items():
    other=P['footprints'][ref]
    assert f['uuid']==other['uuid'] and f['schematic_path']==other['schematic_path']
    for a,b in zip(f['pads'],other['pads']):
        assert a['net']==b['net'] and a['number']==b['number']
        assert abs(b['position'][0]-a['position'][0]-57)<1e-6
        assert abs(b['position'][1]-a['position'][1]-37)<1e-6
checks['carrier']['product_instance_equivalence']=True
checks['carrier']['schematic_parity']='Standalone carrier has no separate schematic; product parity passed, and every product UUID/pad/net translated exactly.'
assert len(N['tracks'])==8 and all(t['width']==.8 and t['layer']=='B.Cu' for t in N['tracks'])
assert all(not p['front_flash'] and p['bottom_flash'] for f in N['footprints'].values() for p in f['pads'] if p['net'])

# Actual Gerber copper, seen from the solder side: front X mirrors once.
fig,ax=plt.subplots(figsize=(10,7))
ax.add_patch(Rectangle((50,-76),36,26,facecolor='#f0dfb8',edgecolor='#333',lw=2))
colors={'/PTT_A':'#bd3434','/PTT_K':'#5a5050','/BYP_A':'#27875c','/BYP_K':'#497381'}
for name,shape in net_shapes.items():plot_shape(ax,shape,colors[name])
for f in N['footprints'].values():
    for p in f['pads']:
        x,y=p['position'];ax.add_patch(Circle((x,-y),p['drill']/2,color='white',ec='#222',lw=.6,zorder=3))
for ref,label in [('J1','PTT +\nJ6-1 red'),('J2','PTT −\nJ6-2 black'),('J3','BYP +\nJ6-3 green'),('J4','BYP −\nJ6-4 black')]:
    x,y=N['footprints'][ref]['position'];ax.text(x,-y-2.1,label,ha='center',va='top',fontsize=10)
for ref,label in [('D1','PTT / red'),('D2','BYP / green')]:
    x,y=N['footprints'][ref]['position'];ax.text(x,-y+4,label,ha='center',fontsize=13,fontweight='bold')
    for p in N['footprints'][ref]['pads']:
        px,py=p['position'];ax.text(px,-py+1.5,'K−' if p['number']=='1' else 'A+',ha='center',fontsize=9)
for ref in ['H1','H2']:
    x,y=N['footprints'][ref]['position'];ax.add_patch(Circle((x,-y),3.25,fill=False,ec='#888',ls='--'))
ax.text(68,-62,'Existing M3 × 8\nkeeper screws',ha='center',va='center',fontsize=10)
ax.set_xlim(88,48);ax.set_ylim(-79,-48);ax.set_aspect('equal');ax.axis('off')
ax.set_title('LP1 — inside enclosure / copper and solder side\nActual exported copper; mirrored once for this rear view',fontsize=16)
fig.tight_layout();fig.savefig(I/'solder-side.png',dpi=170);plt.close(fig)

# Mechanical registration from the component side, with dimensioned axes.
fig,ax=plt.subplots(figsize=(10,7))
ax.add_patch(Rectangle((0,0),36,26,fc='#ebd5a4',ec='black',lw=2))
for ref,xy in C['led_centers'].items():
    x,y=xy;ax.add_patch(Circle((x,y),2.5,fc='#c74747' if ref=='D1' else '#46a770',alpha=.8))
    ax.text(x,y-4,ref+' '+('PTT' if ref=='D1' else 'BYP'),ha='center',fontsize=12)
    for dx in [-1.27,1.27]:ax.add_patch(Circle((x+dx,y),.5,fc='white',ec='black'))
for xy in C['mount_centers'].values():
    ax.add_patch(Circle(xy,1.7,fc='white',ec='black'))
    ax.add_patch(Circle(xy,3.25,fill=False,ls='--',ec='#777'))
for xy in C['wire_pads'].values():ax.add_patch(Circle(xy,.6,fc='white',ec='black'))
for a,b,label in [((0,-4),(36,-4),'36 mm'),((5,3),(31,3),'26 mm LED centers')]:
    ax.annotate('',a,b,arrowprops={'arrowstyle':'<->'});ax.text((a[0]+b[0])/2,a[1]-1.8,label,ha='center',fontsize=12)
ax.annotate('',(40,0),(40,26),arrowprops={'arrowstyle':'<->'});ax.text(42,13,'26 mm',rotation=90,va='center',fontsize=12)
ax.annotate('',(18,5),(18,21),arrowprops={'arrowstyle':'<->'});ax.text(20,13,'16 mm screw centers',rotation=90,va='center',fontsize=10)
ax.set_xlim(-3,46);ax.set_ylim(29,-8);ax.set_aspect('equal');ax.axis('off')
ax.set_title('LP1 — panel-facing side / no copper\nPCB datum (0,0) at upper left; all dimensions in mm',fontsize=16)
fig.tight_layout();fig.savefig(I/'mounting-layout.png',dpi=170);plt.close(fig)

# Scaled section through an LED, not a decorative mockup.
fig,ax=plt.subplots(figsize=(11,5))
ax.add_patch(Rectangle((-10,0),1.5,12,fc='#d7b276',ec='black'))
for y,h in [(0,3.75),(8.25,3.75)]:
    ax.add_patch(Rectangle((-8.5,y),3,h,fc='#8c96a4',ec='black'))
for y in [2.5,8.25]:
    ax.add_patch(Rectangle((-5.5,y),3.9,1.25,fc='#8c96a4',ec='black'))
for y in [2.5,8.5]:
    ax.add_patch(Rectangle((-1.6,y),1.6,1,fc='#ccc',ec='black'))
for y,h in [(0,3.4),(8.6,3.4)]:
    ax.add_patch(Rectangle((0,y),3,h,fc='#53647a',ec='black'))
ax.add_patch(Rectangle((-1.6,3.5),6,5,fc='#c74747',ec='black'))
ax.plot([-10.8,-1.6],[6,6],color='#b88943',lw=3)
ax.annotate('PCB 1.5 mm',xy=(-9.25,0),xytext=(-13,-2),ha='center',arrowprops={'arrowstyle':'-'})
ax.annotate('Existing keeper',xy=(-7,0),xytext=(-6,-4),ha='center',arrowprops={'arrowstyle':'-'})
ax.annotate('Existing panel',xy=(1.5,0),xytext=(3,-2),ha='center',arrowprops={'arrowstyle':'-'})
ax.text(5,6,'LED lens',va='center')
ax.annotate('',(-8.5,14),(-1.6,14),arrowprops={'arrowstyle':'<->'})
ax.text(-5.05,15,'6.9 mm body-to-PCB lead stand-off',ha='center',fontsize=12)
ax.text(-11.5,10,'Solder\nfrom rear',ha='right',fontsize=11)
ax.set_xlim(-17,10);ax.set_ylim(-6,18);ax.set_aspect('equal');ax.axis('off')
ax.set_title('Installed LED section — schematic through the lead passage\nKeeper stays unchanged; PCB touches its rear bridge',fontsize=15)
fig.tight_layout();fig.savefig(I/'installed-section.png',dpi=170);plt.close(fig)

# Stock plan: one copper-up setup; the user explicitly omitted the jig.
fig,ax=plt.subplots(figsize=(11,7))
ax.add_patch(Rectangle((0,0),150,100,fc='#f1e5cb',ec='black',lw=2))
ax.add_patch(Rectangle((57,37),36,26,fc='#dcc184',ec='#333',lw=1.5))
for i,(x,y,d) in enumerate(C['registration_holes_panel'],1):
    ax.add_patch(Circle((x,y),d/2,fc='white',ec='black'));ax.add_patch(Circle((x,y),d/2+1,fill=False,ls='--',ec='#777'))
    ax.text(x,y+6,f'P{i} Ø{d:.2f}',ha='center',fontsize=11)
for y in [37,63]:ax.plot([74,76],[y,y],color='#c53939',lw=5)
ax.text(75,50,'LP1\n36 × 26',ha='center',va='center',fontsize=13)
ax.text(75,5,'Keep stock bonded; separate last with two 2 mm tabs',ha='center',fontsize=10)
ax.set_xlim(-5,155);ax.set_ylim(-5,105);ax.set_aspect('equal');ax.set_xlabel('Panel X, mm');ax.set_ylabel('Panel Y, mm')
ax.set_title('Makera 150 × 100 × 1.5 mm blank — copper-up work view\nLower-left XY0; copper-surface Z0; no jig, pins or physical flip',fontsize=14)
fig.tight_layout();fig.savefig(I/'carrier-layout.png',dpi=160);plt.close(fig)

# Exact 1:1 paper check before making a PCB; front and rear orientation explicit.
pdf=canvas.Canvas(str(O/'lp1-fit-template.pdf'),pagesize=(210*mm,297*mm))
pdf.setTitle('LP1 1:1 fit template - C1 keeper')
pdf.setFont('Helvetica-Bold',15);pdf.drawString(20*mm,275*mm,'LP1 keeper board - paper fit check')
pdf.setFont('Helvetica',10)
for i,line in enumerate(['Print at 100% / Actual size. Disable Fit to page.',
                         'Check the 50 mm ruler, cut the outline and pierce the two M3 centers.',
                         'Hold against the BACK of the existing C1 keeper. No drilling into prints.',
                         'The LEDs remain 26 mm apart; screw centers remain 16 mm apart.']):
    pdf.drawString(20*mm,(263-6*i)*mm,line)
for rear,left in [(False,30),(True,112)]:
    top=220
    pdf.drawString(left*mm,(top+7)*mm,'Rear / solder side' if rear else 'Panel-facing side')
    pdf.rect(left*mm,(top-26)*mm,36*mm,26*mm)
    for ref,f in N['footprints'].items():
        for pad in f['pads']:
            x,y=pad['position'];x-=50;y-=50
            if rear:x=36-x
            pdf.circle((left+x)*mm,(top-y)*mm,pad['drill']/2*mm)
    for ref,xy in C['led_centers'].items():
        x,y=xy
        if rear:x=36-x
        pdf.drawCentredString((left+x)*mm,(top-y-4)*mm,ref)
pdf.line(30*mm,175*mm,80*mm,175*mm)
for x in [30,80]:pdf.line(x*mm,173*mm,x*mm,177*mm)
pdf.drawCentredString(55*mm,169*mm,'50 mm scale check')
pdf.drawString(20*mm,153*mm,'Paper checks XY only. The assembled LEDs need a 6.9 mm lead stand-off.')
pdf.save()
(E/'export-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print('LP1 exports passed: four isolated connected nets, 10 product / 10 stock drills, no registration; figures and 1:1 PDF generated.')
