import Rhino,os,json,traceback,System
from System import Guid,Array,Object

from System.Collections.Generic import Dictionary
from Rhino.Geometry import Brep,Extrusion
root=os.path.dirname(__file__)
def invoke(t,name,*args):
    return t.GetMethod(name).Invoke(None,Array[Object](args))
def check_sizes(builder,frame,items,pairs,ui,log):
    from Rhino.Geometry import Plane,Transform
    sample=Dictionary[Guid,Brep]()
    expected={}
    for pair,(width,thickness) in zip(pairs,[(35.,12.),(25.,6.),(32.5,8.)]):
        steel=items[pair.Steel]
        edge=next(e for e in steel.Edges if e.IsLinear(.01) and abs(e.GetLength()-pair.Fin.Width)<.01)
        plane=Plane(edge.PointAtNormalizedLength(.5),edge.PointAtEnd-edge.PointAtStart)
        for key,scale in [(pair.Steel,width/pair.Fin.Width),(pair.Mica,thickness/pair.Fin.SourceThickness)]:
            part=items[key].DuplicateBrep()
            assert part.Transform(Transform.Scale(plane,1.,1.,scale))
            sample.Add(key,part)
        expected[pair.Steel]=(plane,width,thickness)
    mixed=invoke(builder,'Match',frame,sample)
    assert mixed.Count==3
    for pair in mixed:
        plane,width,thickness=expected[pair.Steel]
        assert abs(pair.Fin.SourceThickness-thickness)<.001
        try:ui.GetType().GetMethod('Calculate').Invoke(ui,Array[Object]([pair.Fin]))
        except System.Reflection.TargetInvocationException as err:
            log.write(str(err.InnerException.ToString().encode('utf8'))+'\n')
            raise
        for part,size in zip(pair.Fin.Parts,[width,8.,width-4.]):
            z=[plane.DistanceTo(v.Location) for v in part.Vertices]
            assert abs(min(z)+size/2)<.001 and abs(max(z)-size/2)<.001
        log.write('width %.2f, input %.2f, centered output 8 OK\n'%(width,thickness))
    invoke(builder,'Validate',mixed)
    # A ceiling fin reverses the height order of the weld and tip.
    mirror=Transform.Mirror(Plane.WorldXY)
    body=frame.DuplicateBrep()
    assert body.Transform(mirror)
    for part in sample.Values:
        assert part.Transform(mirror)
    inverted=invoke(builder,'Match',body,sample)
    assert inverted.Count==mixed.Count
    for pair in inverted:
        ui.GetType().GetMethod('Calculate').Invoke(ui,Array[Object]([pair.Fin]))
        assert all(part.IsValid for part in pair.Fin.Parts)
    invoke(builder,'Validate',inverted)
    log.write('inverted fins OK\n')

def run(log):
    asm=Rhino.PlugIns.PlugIn.Find(Guid('387062db-ce35-4b63-a534-3f50914fc389')).GetType().Assembly
    builder=asm.GetType('MH.Builder')
    src=Rhino.RhinoDoc.OpenHeadless(os.path.join(root,'TESTDUNGKHOI.3dm'))
    try:
        frame=src.Objects.FindId(Guid('96dec092-85c8-423b-8403-6ce161e34063')).Geometry
        items=Dictionary[Guid,Brep]()
        for obj in src.Objects:
            g=obj.Geometry
            if isinstance(g,Extrusion):g=g.ToBrep(True)
            if isinstance(g,Brep) and g.IsSolid and g.GetBoundingBox(True).Center.X<59000:items.Add(obj.Id,g)
        pairs=invoke(builder,'Match',frame,items)
        log.write('pairs %d of %d objects\n'%(pairs.Count,items.Count))
        ui=System.Activator.CreateInstance(asm.GetType('MH.Config'),Array[Object]([System.Int32(pairs.Count),System.Int32(items.Count-2*pairs.Count)]))
        assert pairs.Count==34
        check_sizes(builder,frame,items,pairs,ui,log)
        log.flush()
        good=0
        for i,a in enumerate(pairs):
            try:
                ui.GetType().GetMethod('Calculate').Invoke(ui,Array[Object]([a.Fin]))
                log.write('%d %.3f %.1f OK\n'%(i+1,a.Fin.Length,a.Fin.Pitch))
                good+=1
            except Exception as ex:log.write('%d %.3f %s\n'%(i+1,a.Fin.Length,str(ex)[:380]))
            log.flush()
        ui.Dispose()
        if good==pairs.Count and good>0:
            invoke(builder,'Validate',pairs)
            invoke(builder,'Commit',src,pairs,True)
            count=sum(1 for obj in src.Objects if (obj.Attributes.Name or '').startswith('MH_') and obj.Geometry.IsValid)
            log.write('valid parts %d\n'%count)
    finally:src.Dispose()
with open(os.path.join(root,'plugin.log'),'w') as log:
    try:run(log)
    except:log.write(traceback.format_exc())
