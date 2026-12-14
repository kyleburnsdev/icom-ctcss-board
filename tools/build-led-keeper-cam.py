"""Build editable LP1 CAM through the installed Robust FreeCAD bridge.

Invoke build() in FreeCAD via Robust execute. Stock remains copper-up, no jig,
physical flip, registration pins or re-zero. Native Engrave/Helix/Pocket/Profile
and holding-tag dressup produce the actual paths. The pinned OEM Carvera post
produces NC; no hand-authored cutter motion is substituted.
"""
from pathlib import Path as FilePath
import hashlib,importlib.util,json,math,re
import FreeCAD as App
import FreeCADGui as Gui
import Part
from Path.Main import Job
from Path.Op import Engrave,Helix,PocketShape,Profile
from Path.Dressup import Tags
from Path.Tool import Controller
from Path.Tool.toolbit import ToolBit
from Path.Main.Gui import Job as JobGui
from Path.Op.Gui import Base as OpGui, Engrave as EngraveGui, Helix as HelixGui, PocketShape as PocketGui, Profile as ProfileGui
from Path.Dressup.Gui import Tags as TagsGui

R=FilePath(__file__).resolve().parents[1]
O=R/'manufacturing/led-keeper-lp1'
E=R/'docs/verification/led-keeper-lp1'
CAD=R/'mechanical/pcb/led-keeper-lp1-cam.FCStd'
POST=R/'tools/post/makera_legacy_post.py'
V=App.Vector
POST_ARGS='--no-show-editor --precision 5 --preamble "G90 G94\nG17\nG54\nM5\nG21\nG0 Z15" --postamble "M5\nG0 Z15\nM30"'
JOBS=[('Job10_CopperIsolation','10-copper-isolation.nc'),
      ('Job50_ComponentAndMountHoles','50-component-and-mount-holes.nc'),
      ('Job60_TabbedSeparation','60-tabbed-separation.nc')]


def reference(doc,name,shape,group):
    obj=doc.addObject('Part::Feature',name)
    obj.Shape=shape
    group.addObject(obj)
    obj.Visibility=False
    return obj


def job(doc,name,description):
    stock=doc.addObject('Part::Box',name+'_Blank')
    stock.Label='Makera single-sided FR4 | copper-up | 150 x 100 x 1.5'
    stock.Length=150;stock.Width=100;stock.Height=1.5
    stock.Placement.Base=V(0,0,-1.5)
    doc.recompute()
    j=Job.Create(name,[stock])
    j.ViewObject.Proxy=JobGui.ViewProvider(j.ViewObject)
    j.ViewObject.addExtension('Gui::ViewProviderGroupExtensionPython')
    j.PostProcessor=['','makera_legacy']
    j.PostProcessor='makera_legacy'
    j.PostProcessorArgs=POST_ARGS
    j.PostProcessorOutputFile=str(O/'review-nc'/dict(JOBS)[name])
    j.Description=description
    for tc in list(j.Tools.Group):
        bit=tc.Tool
        doc.removeObject(tc.Name)
        if bit:doc.removeObject(bit.Name)
    for prop in ['ExtXneg','ExtXpos','ExtYneg','ExtYpos','ExtZneg','ExtZpos']:
        if hasattr(j.Stock,prop):setattr(j.Stock,prop,0)
    j.addProperty('App::PropertyFile','PinnedCarveraPost','Output')
    j.PinnedCarveraPost=str(POST)
    j.addProperty('App::PropertyString','WorkDatum','Setup')
    j.WorkDatum='G54 XY0 lower-left copper-up blank; original exposed copper Z0 throughout; no jig'
    stock.Visibility=False
    return j


def tool(j,name,number,diameter,feed,plunge,shape='endmill.fcstd'):
    b=ToolBit.from_shape_id(shape).attach_to_doc(doc=j.Document)
    b.Label=name;b.Diameter=diameter;b.ShankDiameter=3.175;b.Length=38
    if hasattr(b,'CuttingEdgeHeight'):b.CuttingEdgeHeight=5.5
    if shape=='v-bit.fcstd':
        b.CuttingEdgeAngle=30;b.TipDiameter=.2
    tc=Controller.Create(name,tool=b,toolNumber=number)
    tc.Label=name
    tc.HorizFeed=f'{feed} mm/min';tc.VertFeed=f'{plunge} mm/min';tc.SpindleSpeed=12000
    j.Proxy.addToolController(tc)
    return tc


def depth(op,final,step):
    for name,value in [('StartDepth',0),('FinalDepth',final),('StepDown',step),('SafeHeight',2),('ClearanceHeight',15)]:
        if hasattr(op,name):
            op.setExpression(name,None);setattr(op,name,value)


def build():
    assert not any(d.FileName and FilePath(d.FileName).resolve()==CAD.resolve() for d in App.listDocuments().values()),'Preserve and close exact LP1 CAM before regeneration'
    data=json.loads((O/'cam-inputs.json').read_text())
    assert not data['physical_flip'] and data['registration_holes']==0
    for filename,digest in data['source_sha256'].items():
        assert hashlib.sha256((R/filename).read_bytes()).hexdigest()==digest,filename
    assert hashlib.sha256(POST.read_bytes()).hexdigest()=='a5a10005b6e40caf6563937c328f2e99da168805fc7f819948e72bf8c2c8b115'
    Gui.activateWorkbench('CAMWorkbench')
    doc=App.newDocument('LP1_SingleSetup_CAM')
    doc.Label='LP1 | Carvera Air | single copper-up setup | no jig'
    geo=doc.addObject('App::DocumentObjectGroup','ManufacturingGeometry')
    summary=doc.addObject('Spreadsheet::Sheet','SetupSummary')
    rows=[('Stock thickness mm',1.5,'BoardThickness'),('Copper isolation depth mm',.1,'IsolationDepth'),
          ('Hole/profile breakthrough mm',.15,'Breakthrough'),('Minimum sacrificial backing mm',3,'BackingMinimum'),
          ('Retained tab thickness mm',.5,'RetainedTabHeight'),('Tab width mm',2,'TabWidth')]
    for row,(label,value,alias) in enumerate(rows,1):
        summary.set('A'+str(row),label);summary.set('B'+str(row),str(value));summary.setAlias('B'+str(row),alias)
    summary.set('A8','Datum');summary.set('B8','Copper-up blank lower-left XY; exposed copper Z0 unchanged')
    summary.set('A9','CAM input SHA256');summary.set('B9',hashlib.sha256((O/'cam-inputs.json').read_bytes()).hexdigest())
    summary.set('A10','Pinned Carvera post SHA256');summary.set('B10',hashlib.sha256(POST.read_bytes()).hexdigest())
    summary.setColumnWidth('A',300);summary.setColumnWidth('B',420)
    backing=doc.addObject('Part::Box','SacrificialBackingReference')
    backing.Label='Reference only | minimum 3 mm continuous sacrificial backing'
    backing.Length=150;backing.Width=100;backing.Height=3;backing.Placement.Base=V(0,0,-4.5)
    backing.Visibility=False
    copper=job(doc,'Job10_CopperIsolation','REVIEW: T2 metal engraving V-bit, 30 deg / 0.2 tip. Copper-up bond on sacrificial backing. Original copper Z0 plus thorough height map. Inspect isolation before proceeding; no datum reset.')
    tc=tool(copper,'T2 Makera PCB metal V-bit 30deg tip0p2',2,3.175,100,30,'v-bit.fcstd')
    wires=[Part.makePolygon([V(x,y,0) for x,y in line]) for line in data['isolation_centerlines']]
    ref=reference(doc,'BottomCopperIsolationCenterlines',Part.makeCompound(wires),geo)
    op=Engrave.Create('IsolateFourIndependentNets',parentJob=copper)
    op.ViewObject.Proxy=OpGui.ViewProvider(op.ViewObject,EngraveGui.Command.res)
    op.BaseShapes=[ref];op.ToolController=tc;depth(op,-.1,.1)
    op.setExpression('FinalDepth','-SetupSummary.IsolationDepth')
    op.Comment='Pre-offset native Gerber copper boundary: 0.20 mm offset; effective V cut width 0.25359 mm at 0.10 mm depth. Ideal retained-copper margin 0.0732 mm.'
    doc.recompute();assert op.Path.Commands
    holes=job(doc,'Job50_ComponentAndMountHoles','REVIEW: T3 corn 0.8 mm, unplated electrical and M3 holes. Same bond, XY and copper Z0/map as Job10. Through-cut 0.15 mm into sacrificial support; no floor zero or jig.')
    for diameter,feed,step in [(1.,100,.02),(1.2,150,.04)]:
        selected=[h for h in data['holes'] if abs(h['diameter']-diameter)<1e-6]
        rings=Part.makeCompound([Part.Wire([Part.makeCircle(diameter/2,V(h['x'],h['y'],0))]) for h in selected])
        ref=reference(doc,'ElectricalHoles_'+str(diameter).replace('.','p'),rings,geo)
        tc=tool(holes,'T3 Corn0p8 bore'+str(diameter).replace('.','p'),3,.8,feed,50)
        op=Helix.Create('Bore_'+str(diameter).replace('.','p'),parentJob=holes)
        op.ViewObject.Proxy=OpGui.ViewProvider(op.ViewObject,HelixGui.Command.res)
        op.Base=[(ref,[f'Edge{i+1}' for i in range(len(selected))])]
        op.ToolController=tc;depth(op,-1.65,step)
        op.setExpression('FinalDepth','-SetupSummary.BoardThickness - SetupSummary.Breakthrough')
        op.StartSide='Inside';op.StartRadius=0;op.StepOver=40
        op.Comment=f'{len(selected)} unplated {diameter:g} mm holes; corn-bit circular interpolation, not twist drilling.'
        doc.recompute();assert op.Path.Commands
    selected=[h for h in data['holes'] if abs(h['diameter']-3.4)<1e-6]
    regions=Part.makeCompound([Part.Face(Part.Wire([Part.makeCircle(1.7,V(h['x'],h['y'],-1.65))])) for h in selected])
    ref=reference(doc,'TwoMountHolePocketFloors',regions,geo)
    tc=tool(holes,'T3 Corn0p8 mount-hole pockets',3,.8,300,50)
    op=PocketShape.Create('PocketTwoM3ClearanceHoles',parentJob=holes)
    op.ViewObject.Proxy=OpGui.ViewProvider(op.ViewObject,PocketGui.Command.res)
    op.Base=[(ref,['Face1','Face2'])];op.ToolController=tc;depth(op,-1.65,.3)
    op.setExpression('FinalDepth','-SetupSummary.BoardThickness - SetupSummary.Breakthrough')
    op.StepOver=40;op.KeepToolDown=True
    doc.recompute();assert op.Path.Commands
    separation=job(doc,'Job60_TabbedSeparation','REVIEW: T3 corn 0.8 mm outside profile, two holding tabs. Same copper Z0/map and bond. Leave 0.5 mm substrate in 2 mm tabs; release only after spindle stops, then trim off machine.')
    # Finished product material is an editable model for native radius compensation.
    product=reference(doc,'FinishedProduct36x26',Part.makeBox(36,26,1.5,V(57,37,-1.5)),geo)
    tc=tool(separation,'T3 Corn0p8 outside profile',3,.8,300,50)
    op=Profile.Create('ProfileFinishedBoard',parentJob=separation)
    op.ViewObject.Proxy=OpGui.ViewProvider(op.ViewObject,ProfileGui.Command.res)
    op.Base=[(product,['Face6'])];op.ToolController=tc;depth(op,-1.65,.3)
    op.Side='Outside';op.processHoles=False;op.processPerimeter=True;op.processCircles=False
    op.setExpression('FinalDepth','-SetupSummary.BoardThickness - SetupSummary.Breakthrough')
    doc.recompute();assert op.Path.Commands
    tags=Tags.Create(op,'RetainTwoTabs')
    tags.ViewObject.Proxy=TagsGui.PathDressupTagViewProvider(tags.ViewObject)
    tags.Width=2;tags.Height=.65;tags.Angle=90;tags.Radius=0
    tags.setExpression('Width','SetupSummary.TabWidth')
    tags.setExpression('Height','SetupSummary.RetainedTabHeight + SetupSummary.Breakthrough')
    tags.Positions=[V(75,36.6,0),V(75,63.4,0)];tags.Disabled=[]
    doc.recompute();assert tags.Path.Commands
    for obj in doc.Objects:
        if hasattr(obj,'ViewObject'):obj.Visibility=False
    geo.Visibility=True
    for child in geo.Group:child.Visibility=False
    product.Visibility=True
    separation.Visibility=True;separation.Operations.Visibility=True
    separation.Tools.Visibility=False;separation.Stock.Visibility=False;separation.Model.Visibility=False
    op.Visibility=False;tags.Visibility=True
    CAD.parent.mkdir(parents=True,exist_ok=True)
    doc.recompute();doc.saveAs(str(CAD))
    Gui.getDocument(doc.Name).activeView().viewTop();Gui.getDocument(doc.Name).activeView().fitAll()
    camera=Gui.getDocument(doc.Name).activeView().getCameraNode()
    camera.position.setValue(75,50,300);camera.height.setValue(35)
    Gui.getDocument(doc.Name).activeView().saveImage(str(R/'docs/images/led-keeper-lp1/native-cam-profile.png'),1500,1000,'White')
    Gui.getDocument(doc.Name).save()
    return {'document':doc.Name,'file':str(CAD),'jobs':[name for name,_ in JOBS],
            'tags':len(tags.Positions),'profile_commands':len(tags.Path.Commands)}


def export(doc):
    assert doc.FileName and FilePath(doc.FileName).resolve()==CAD.resolve(),'Bind the exact saved LP1 CAM document'
    spec=importlib.util.spec_from_file_location('makera_legacy_post',POST)
    post=importlib.util.module_from_spec(spec);spec.loader.exec_module(post)
    out=O/'review-nc';out.mkdir(exist_ok=True)
    report={'post':str(POST.relative_to(R)),'post_sha256':hashlib.sha256(POST.read_bytes()).hexdigest(),
            'post_source':'MakeraInc/CarveraProfiles de08a657bdc9c230a094dbdba792acd70bfcdf32',
            'post_args':POST_ARGS,'files':{}}
    for name,filename in JOBS:
        job=doc.getObject(name);objects=[];previous=None
        # A dressup replaces its base profile in the output; never export both.
        ops=list(job.Operations.Group)
        if name=='Job60_TabbedSeparation':ops=[doc.RetainTwoTabs]
        for op in ops:
            tc=op.ToolController if hasattr(op,'ToolController') else op.Base.ToolController
            assert op.Path.Commands and 'Invalid' not in op.State
            if tc.ToolNumber!=previous:
                tc.Proxy.execute(tc);objects.append(tc);previous=tc.ToolNumber
            objects.append(op)
        raw=post.export(objects,str(out/filename),POST_ARGS)
        lines=['(LP1 REVIEW - CARVERA AIR - SINGLE COPPER-UP SETUP - NO JIG)',
               '(G54 XY0 LOWER LEFT OF COPPER-UP BLANK; KEEP ORIGINAL COPPER Z0 AND MAP)',
               '(3 MM MINIMUM SACRIFICIAL BACKING; NO ALUMINIUM FLOOR REFERENCE)']
        for line in raw.splitlines():
            # The pinned OEM post emits an empty G4. Use the established Carvera
            # seconds dwell after spindle start; no cutter motion is altered.
            if line.strip()=='G4':continue
            lines.append(line)
            if line.startswith('M3 '):lines.append('G4 S2')
        # OEM appends a redundant G21 after its postamble. Keep M30 as the final
        # executable instruction, refusing any unexpected post-program content.
        end=next(i for i in range(len(lines)-1,-1,-1) if lines[i].strip()=='M30')
        assert all(line.strip() in ['', 'G21'] for line in lines[end+1:])
        lines=lines[:end+1]
        (out/filename).write_text('\n'.join(lines)+'\n')
        report['files'][filename]={'job':name,'operations':[op.Name for op in ops],
                                  'commands':sum(len(op.Path.Commands) for op in ops),
                                  'sha256':hashlib.sha256((out/filename).read_bytes()).hexdigest()}
    report['native_source_sha256']=hashlib.sha256(CAD.read_bytes()).hexdigest()
    (E/'cam-post.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def inspect_reopen():
    assert not any(d.FileName and FilePath(d.FileName).resolve()==CAD.resolve() for d in App.listDocuments().values())
    doc=App.openDocument(str(CAD));doc.recompute()
    record={'freecad':App.Version(),'source_sha256':hashlib.sha256(CAD.read_bytes()).hexdigest(),'jobs':{}}
    for name,_ in JOBS:
        j=doc.getObject(name);record['jobs'][name]=[]
        for op in j.Operations.Group:
            assert op.Path.Commands and 'Invalid' not in op.State,(op.Name,op.State)
            record['jobs'][name].append({'name':op.Name,'commands':len(op.Path.Commands),'state':list(op.State)})
    assert len(doc.RetainTwoTabs.Positions)==2
    record['tags']={'width_mm':doc.RetainTwoTabs.Width.Value,'height_from_final_depth_mm':doc.RetainTwoTabs.Height.Value,
                    'positions':[[v.x,v.y,v.z] for v in doc.RetainTwoTabs.Positions]}
    record['post']='makera_legacy';record['work_zero']='one copper-surface Z0; no jig, no flip'
    (E/'cam-reopen.json').write_text(json.dumps(record,indent=2)+'\n')
    return doc
