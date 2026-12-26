# coding: utf-8
import Rhino as R, rhinoscriptsyntax as rs, scriptcontext as sc, math, traceback, os
from math import sin,cos,pi,sqrt
G=R.Geometry
P=G.Point3d
tmp=r'C:\Users\drago\AppData\Local\Temp\HV_trial_2712'
dest=r'D:\CONG VIEC\LINH TINH\CHATGPT\RHINODUNGKHOI\Hoang_Vu_Thu_02.3dm'
log=open(tmp+'\\log4.txt','w')
def note(s):
    log.write(str(s)+'\n')
    log.flush()

import json
V=G.Vector3d
def wall(rows,col):
    if col<3:
        points=[P(row[col],-4000,row[0]) for row in rows]
        vec=V(0,6000,0)
    else:
        points=[P(0,row[col],row[0]) for row in rows]
        vec=V(6500,0,0)
    return G.Surface.CreateExtrusion(G.Curve.CreateInterpolatedCurve(points,3),vec)
def intersect(a,b):
    ok,lines,pts=G.Intersect.Intersection.SurfaceSurface(a,b,.001)
    if not ok or len(lines)!=1: raise Exception('intersection')
    return lines[0]
def section_at(rail,z):
    lo=rail.Domain.Min
    hi=rail.Domain.Max
    if rail.PointAtStart.Z>rail.PointAtEnd.Z: lo,hi=hi,lo
    for _ in range(40):
        mid=(lo+hi)/2.
        if rail.PointAt(mid).Z<z: lo=mid
        else: hi=mid
    return rail.PointAt(mid)
def build():
    doc=R.FileIO.File3dm.Read(dest)
    data=json.load(open(tmp+'\\rails.json'))
    old=[o for o in doc.Objects if o.Attributes.Name in ('Than dai','Goi chi')]
    assert len(old)==12
    layers=dict((l.Name[:2],l.Index) for l in doc.AllLayers)
    for oid in [o.Attributes.ObjectId for o in old]: doc.Objects.Delete(oid)
    for i,rows in enumerate(data):
        walls=[wall(rows,j) for j in range(1,5)]
        a=intersect(walls[0],walls[3])
        b=intersect(walls[1],walls[2])
        note(('intersection',a.GetLength(),b.GetLength()))
        stations=[]
        for row in rows:
            z=row[0]
            p=section_at(a,z)
            q=section_at(b,z)
            stations.append((z,p.X,q.X,q.Y,p.Y))
        for sign in [-1,1]:
            for j in range(3):
                loft=[]
                for z,l,r,f,bk in stations:
                    width=r-l
                    depth=bk-f
                    shear=0.255 if i else 0.
                    # Outer section runs obliquely to the facade
                    span=width-shear*depth
                    def corner(u,v):
                        dx=(width-shear*depth)/(1-shear**2)
                        dy=depth-shear*dx
                        return P(sign*(l+u*dx+shear*(1-v)*dy),f+v*dy+shear*u*dx,z)
                    scale=4491.5/11290.
                    def gap(u,v,right):
                        p=corner(u,v)
                        x=2541.75+sign*p.X*scale
                        y=1808-p.Y*scale
                        if i:
                            bound=4338+1.444*(y-2204) if right else 4081+1.386*(y-2204)
                        else:
                            bound=3616+.84*(y-2204)+max(0.,min(18.,(y-2320)*1.1)) if right else 3426+.818*(y-2204)
                        return x-bound
                    a0=gap(0,0,False)
                    a1=gap(1,1,True)
                    uL=-a0/(gap(1,0,False)-a0)
                    vL=-a0/(gap(0,1,False)-a0)
                    uR=a1/(a1-gap(0,1,True))
                    vR=a1/(a1-gap(1,0,True))
                    def positive(x):
                        return .5*(x+sqrt(x*x+.0004))+.003
                    uL,vL,uR,vR=map(positive,[uL,vL,uR,vR])
                    inset=17./depth
                    k=47./span
                    pts=[[corner(uL,inset),corner(1,inset),corner(1,1-vR),corner(1-uR,1),corner(0,1),corner(0,inset+vL)],
                         [corner(uL,0),corner(uL+k,0),corner(uL+k,inset),corner(uL,inset)],
                         [corner(1-k,0),corner(1,0),corner(1,inset),corner(1-k,inset)]][j]
                    loft.append(G.PolylineCurve(pts+[pts[0]]))
                result=G.Brep.CreateFromLoft(loft,P.Unset,P.Unset,G.LoftType.Normal,False)
                shell=G.Brep.JoinBreps(result,.01)[0] if len(result)>1 else result[0]
                shell.Faces.SplitKinkyFaces()
                solid=shell.CapPlanarHoles(.01)
                assert solid.IsValid and solid.IsSolid
                if solid.SolidOrientation==G.BrepSolidOrientation.Inward: solid.Flip()
                attr=R.DocObjects.ObjectAttributes()
                attr.LayerIndex=layers['06' if j else '05']
                attr.Name=('Ngoai' if i else 'Trong')+(' Trai' if sign<0 else ' Phai')+[' - Than',' - Go 1',' - Go 2'][j]
                mp=G.MeshingParameters()
                mp.Tolerance=.15
                mp.MaximumEdgeLength=100.
                meshes=G.Mesh.CreateFromBrep(solid,mp)
                assert len(meshes)==solid.Faces.Count
                for face,mesh in zip(solid.Faces,meshes): face.SetMesh(G.MeshType.Render,mesh)
                doc.Objects.AddBrep(solid,attr)
                note(attr.Name)
    path=tmp+'\\final.3dm'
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

