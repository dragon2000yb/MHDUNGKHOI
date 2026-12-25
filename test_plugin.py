import Rhino,os,json,traceback,System
from System import Guid,Array,Object

from System.Collections.Generic import Dictionary
from Rhino.Geometry import Brep,Extrusion
root=os.path.dirname(__file__)
def invoke(t,name,*args):
    return t.GetMethod(name).Invoke(None,Array[Object](args))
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
