# coding: utf-8
import Rhino as R, rhinoscriptsyntax as rs, scriptcontext as sc, math, traceback, os
from math import sin,cos,pi,sqrt
G=R.Geometry
P=G.Point3d
tmp=r'C:\Users\drago\AppData\Local\Temp\HV_trial_2712'
dest=r'D:\CONG VIEC\LINH TINH\CHATGPT\RHINODUNGKHOI\Hoang_Vu_Thu_03.3dm'
log=open(tmp+'\\softlog.txt','w')
def note(s):
    log.write(str(s)+'\n')
    log.flush()

import json
V=G.Vector3d
def rail(knots,ctrl,u,sign,w,fraction,offset):
    crv=G.NurbsCurve(3,False,6,len(ctrl))
    for idx,(z,x,b,f) in enumerate(ctrl):
        depth=(b-f)/u[0]*fraction+offset
        crv.Points.SetPoint(idx,P(sign*(x+w*u[0]+depth*u[1]),b+w*u[1]-depth*u[0],z))
    for idx,val in enumerate(knots): crv.Knots[idx]=val
    assert crv.IsValid
    return crv
def build():
    doc=R.FileIO.File3dm.Read(dest)
    layers=dict((l.Name[:2],l.Index) for l in doc.AllLayers)
    old=[o.Attributes.ObjectId for o in doc.Objects if o.Attributes.Name.startswith(('Trong ','Ngoai '))]
    assert len(old)==12
    for oid in old: doc.Objects.Delete(oid)
    for i,(knots,ctrl,u,width) in enumerate(json.load(open(tmp+'\\soft.json'))):
        for sign in [-1,1]:
            for j,(w0,w1,start) in enumerate([(0,width,0),(0,47,1),(width-47,width,1)]):
                corners=[(w0,start,-17*start),(w1,start,-17*start),(w1,1,-17 if not j else 0),(w0,1,-17 if not j else 0)]
                rails=[rail(knots,ctrl,u,sign,*args) for args in corners]
                faces=[G.NurbsSurface.CreateRuledSurface(a,b).ToBrep() for a,b in zip(rails,rails[1:]+rails[:1])]
                shell=G.Brep.JoinBreps(faces,.001)[0]
                solid=shell.CapPlanarHoles(.001)
                assert solid.IsValid and solid.IsSolid and solid.Faces.Count==6
                if solid.SolidOrientation==G.BrepSolidOrientation.Inward: solid.Flip()
                attr=R.DocObjects.ObjectAttributes()
                attr.LayerIndex=layers['06' if j else '05']
                attr.Name=('Ngoai' if i else 'Trong')+(' Trai' if sign<0 else ' Phai')+[' - Than',' - Go 1',' - Go 2'][j]
                if not j:
                    wall=[o.Geometry for o in doc.Objects if o.Attributes.Name==('Canh 1550' if i else 'Nen cong chinh') and (not i or sign*o.Geometry.GetBoundingBox(True).Center.X>0)][0]
                    h=knots[-1]
                    errors=[]
                    for z in range(h-600,h+1,10):
                        for k in range(11):
                            p=rails[0].PointAt(z)+k*.1*(rails[1].PointAt(z)-rails[0].PointAt(z))
                            errors.append(p.DistanceTo(wall.ClosestPoint(p)))
                    note((attr.Name,'gap',max(errors),'curvature',rails[0].CurvatureAt(h-600).Length))
                    assert max(errors)<.001
                    attr.SetUserString('Tiep xuc tuong (mm)','600')
                    attr.SetUserString('Cao do (mm)','%s - %s'%(h-600,h))
                mp=G.MeshingParameters()
                mp.Tolerance=.12
                mp.MaximumEdgeLength=90.
                meshes=G.Mesh.CreateFromBrep(solid,mp)
                assert len(meshes)==solid.Faces.Count
                for face,mesh in zip(solid.Faces,meshes): face.SetMesh(G.MeshType.Render,mesh)
                doc.Objects.AddBrep(solid,attr)
    path=dest.replace('Thu_03','Thu_04')
    assert not os.path.exists(path)
    note(doc.Write(path,8))
    check=R.FileIO.File3dm.Read(path)
    note((check.Objects.Count,sum(o.Geometry.IsValid and o.Geometry.IsSolid for o in check.Objects)))
try:
    build()
except:
    note(traceback.format_exc())
finally:
    log.close()

