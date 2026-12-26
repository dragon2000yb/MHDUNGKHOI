# coding: utf-8
import Rhino as R, rhinoscriptsyntax as rs, scriptcontext as sc, System, json, math, traceback, os
from System.Drawing import Color
G=R.Geometry
P=G.Point3d
root=r'D:\CONG VIEC\LINH TINH\CHATGPT\RHINODUNGKHOI\Hoang Vu'
log=open(root+'\\Du lieu dung hinh\\led_log.txt','w')
def run():
    assert os.path.normcase(sc.doc.Path)==os.path.normcase(root+'\\Hoang Vu.3dm')
    old=[o for o in sc.doc.Objects if (o.Name or '').startswith(('Trong ','Ngoai ')) and ' - Go ' in o.Name]
    assert len(old)==8
    # Generate from the current front surface of each steel body.
    solids=[]
    for o in old:
        prefix=o.Name.split(' - Go')[0]
        body=next(b.Geometry for b in sc.doc.Objects if b.Name==prefix+' - Than')
        source=o.Geometry
        i=1 if prefix.startswith('Ngoai') else 0
        sign=-1 if 'Trai' in prefix else 1
        data=json.load(open(root+'\\Du lieu dung hinh\\soft.json'))[i]
        knots,ctrl,u,width=data
        w=23.5 if o.Name.endswith('1') else width-23.5
        rail=G.NurbsCurve(3,False,6,len(ctrl))
        for idx,(z,x,b,f) in enumerate(ctrl):
            depth=(b-f)/u[0]-17
            rail.Points.SetPoint(idx,P(sign*(x+w*u[0]+depth*u[1]),b+w*u[1]-depth*u[0],z))
        for idx,k in enumerate(knots): rail.Knots[idx]=k
        across=G.Vector3d(sign*u[0],u[1],0)
        outward=G.Vector3d(sign*u[1],-u[0],0)
        sections=[]
        count=int(rail.GetLength()/60)+1
        for t in rail.DivideByCount(count,True):
            p=rail.PointAt(t)
            tangent=rail.TangentAt(t)
            normal=G.Vector3d.CrossProduct(across,tangent)
            normal.Unitize()
            if normal*outward<0: normal=-normal
            side=G.Vector3d.CrossProduct(tangent,normal)
            side.Unitize()
            if side*across<0: side=-side
            points=[p-15*side,p+15*side,p+15*side+15*normal,p-15*side+15*normal]
            assert abs(points[0].DistanceTo(points[1])-30)<.00001
            assert abs(points[1].DistanceTo(points[2])-15)<.00001
            sections.append(G.PolylineCurve(points+[points[0]]))
        loft=G.Brep.CreateFromLoft(sections,P.Unset,P.Unset,G.LoftType.Normal,False)
        joined=G.Brep.JoinBreps(loft,.01)[0] if len(loft)>1 else loft[0]
        joined.Faces.SplitKinkyFaces()
        solid=joined.CapPlanarHoles(.01)
        assert solid.IsValid and solid.IsSolid
        if solid.SolidOrientation==G.BrepSolidOrientation.Inward: solid.Flip()
        solids.append((o,solid,prefix+' - LED '+o.Name[-1]))
    layer=rs.AddLayer('LED - 30x15',Color.FromArgb(255,218,70))
    idx=sc.doc.Layers.FindByFullPath(layer,True)
    for obj,solid,name in solids:
        attr=obj.Attributes.Duplicate()
        attr.Name=name
        attr.LayerIndex=idx
        attr.ColorSource=R.DocObjects.ObjectColorSource.ColorFromLayer
        attr.MaterialSource=R.DocObjects.ObjectMaterialSource.MaterialFromLayer
        attr.SetUserString('LED width mm','30')
        attr.SetUserString('LED height mm','15')
        sc.doc.Objects.Replace(obj.Id,solid)
        sc.doc.Objects.ModifyAttributes(obj.Id,attr,True)
        log.write(name+' valid closed 30x15\n')
    for obj in sc.doc.Objects:
        if (obj.Name or '').endswith(' - Than') and (obj.Name or '').startswith(('Trong ','Ngoai ')):
            attr=obj.Attributes.Duplicate()
            attr.ColorSource=R.DocObjects.ObjectColorSource.ColorFromObject
            attr.ObjectColor=Color.FromArgb(72,94,115)
            sc.doc.Objects.ModifyAttributes(obj.Id,attr,True)
    rs.UnselectAllObjects()
    rs.CurrentView('Perspective')
    rs.ViewDisplayMode('Perspective','Shaded')
    rs.ViewCameraTarget('Perspective',(11000,-28000,10000),(0,0,5300))
    rs.ZoomExtents()
    sc.doc.Views.Redraw()
    opts=R.FileIO.FileWriteOptions()
    assert sc.doc.WriteFile(sc.doc.Path,opts)
    log.write('SAVED '+sc.doc.Path+'\n')
    bitmap=sc.doc.Views.ActiveView.CaptureToBitmap(System.Drawing.Size(1400,1100))
    bitmap.Save(root+'\\Hoang Vu.png',System.Drawing.Imaging.ImageFormat.Png)
try:
    run()
except:
    log.write(traceback.format_exc())
finally:
    log.close()

