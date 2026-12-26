# coding: utf-8
import Rhino as R, rhinoscriptsyntax as rs, scriptcontext as sc, math, traceback, os
from math import sin,cos,pi,sqrt
G=R.Geometry
P=G.Point3d
tmp=r'C:\Users\drago\AppData\Local\Temp\HV_trial_2712'
dest=r'D:\CONG VIEC\LINH TINH\CHATGPT\RHINODUNGKHOI\Hoang_Vu_Thu_02.3dm'
log=open(tmp+'\\log2.txt','w')
def note(s):
    log.write(str(s)+'\n')
    log.flush()
def layer(n,c):
    rs.CurrentLayer(rs.AddLayer(n,c))
def add(b,n):
    if not b or not b.IsValid: raise Exception(n)
    if not b.IsSolid: note('open '+n)
    if b.SolidOrientation==G.BrepSolidOrientation.Inward: b.Flip()
    oid=sc.doc.Objects.AddBrep(b)
    rs.ObjectName(oid,n)
def poly(pts):
    return G.PolylineCurve([P(*v) for v in pts+[pts[0]]])
def ext(pts,vec,n):
    b=G.Surface.CreateExtrusion(poly(pts),G.Vector3d(*vec)).ToBrep()
    add(b.CapPlanarHoles(.01),n)
def panel(pts,y,t,n):
    ext([(x,y,z) for x,z in pts],(0,t,0),n)
def arc(r,h=3000):
    return [(r*cos(i*pi/64),h+r*sin(i*pi/64)) for i in range(65)]
def arch(r,h,b):
    return [(r,b)]+arc(r,h)+[(-r,b)]
def band(r,w,h,b,y,t,n):
    panel(arch(r,h,b)+arch(r-w,h,b)[::-1],y,t,n)
def rib(rail,a,b,d,e,n):
    # Cross sections stay horizontal at each measured elevation.
    sections=[]
    for x,y,z in rail:
        def pt(u,v):
            return (side*(x+u*dx+v*dy),y-u*dy+v*dx,z)
        sections.append(poly([pt(a,d),pt(b,d),pt(b,e),pt(a,e)]))
    surf=G.Brep.CreateFromLoft(sections,P.Unset,P.Unset,G.LoftType.Normal,False)
    shell=G.Brep.JoinBreps(surf,.01)[0] if len(surf)>1 else surf[0]
    shell.Faces.SplitKinkyFaces()
    add(shell.CapPlanarHoles(.01),n)
def build():
    global side,dx,dy
    if rs.AllObjects() or sc.doc.Path: raise Exception('requires blank')
    sc.doc.AdjustModelUnitSystem(R.UnitSystem.Millimeters,False)
    sc.doc.ModelAbsoluteTolerance=.01
    rs.EnableRedraw(False)
    layer('01 - Nen vom',(53,73,91))
    panel(arch(1900,8300,0)+arch(1000,3000,0)[::-1],0,180,'Nen cong chinh')
    panel(arch(998,3000,800),135,30,'Kinh cua tam')
    for side in [-1,1]:
        layer('02 - Canh xien',(78,99,115))
        x,y=1900.,0.
        for length,run,h,k in [(1550,1500.,8100,7700),(2700,2245.,7500,6939)]:
            rise=sqrt(length**2-run**2)
            u,v=run/length,rise/length
            def plane(a,b,z):
                return (side*(x+a*u-b*v),y+a*v+b*u,z)
            ext([plane(0,0,0),plane(length,0,0),plane(length,0,k),plane(0,0,h)],(-side*v*120,u*120,0),'Canh '+str(length))
            if length==2700:
                layer('03 - Nep dung',(208,158,91))
                for j in range(4):
                    c=100+j*2500./3
                    for off,w,t in [(0,200,80.101),(-46,17,83),(46,17,83)]:
                        l=c+off-w/2.
                        r=l+w
                        ext([plane(a,0,z) for a,z in [(l,0),(r,0),(r,h+(k-h)*r/length),(l,h+(k-h)*l/length)]],(side*v*t,-u*t,0),'Nep dung')
            x+=run
            y+=rise
        layer('04 - O bau duc',(227,182,111))
        for rad,width,depth in [(565,45,60),(500,42,90),(444,18,105)]:
            def oval(r):
                return arc(r,3000)+[(x,4000-z) for x,z in arc(r,3000)[::-1]]
            def ovpt(x,z):
                return (side*(2720+x*.96774+depth*.25196),211+x*.25196-depth*.96774,z)
            loops=[poly([ovpt(a,b) for a,b in oval(rr)]) for rr in (rad,rad-width)]
            face=G.Brep.CreatePlanarBreps(loops,.01)[0].Faces[0]
            add(face.CreateExtrusion(G.LineCurve(P.Origin,P(-side*.25196*depth,.96774*depth,0)),True),'Khung oval')
        note('wings')
        for outer in [True,False]:
            if outer:
                dx,dy=.827,.562
                rail=[(4250,-1300,0),(4480,-1460,470),(4720,-1620,1100),(4780,-1660,1650),(4700,-1605,2150),(4430,-1420,2750),(3950,-1095,3400),(3370,-700,4150),(2920,-395,4900),(2760,-285,5500),(2650,-210,6200),(2620,-190,7100),(2620,-190,7900)]
                # Outer projection follows the side elevation.
                rail=[(x,y+451,z) for x,y,z in rail]
            else:
                dx,dy=.63,.7766
                rail=[(2860,-1450,0),(3050,-1685,450),(3280,-1968,1100),(3335,-2035,1700),(3250,-1930,2300),(3010,-1634,2920),(2670,-1215,3550),(2300,-760,4200),(1980,-365,4870),(1840,-192,5450),(1760,-94,6150),(1730,-57,7000),(1730,-57,8300)]
                rail=[(x,y+162,z) for x,y,z in rail]
            before=set(rs.AllObjects())
            layer('05 - Dai cong',(197,143,78))
            rib(rail,-110,110,-170,110,'Than dai')
            layer('06 - Chi noi',(255,222,153))
            for v in [-146,82]:
                rib(rail,106,135,v,v+26,'Goi chi')
            parts=list(set(rs.AllObjects())-before)
            delta=-(1426 if outer else 2085)-rs.BoundingBox(parts)[0].Y
            rs.MoveObjects(parts,(0,delta,0))
            note(('projection',rs.BoundingBox(parts)[0].Y))
    layer('07 - Bac cap',(151,161,167))
    for j in range(5):
        r=2500-300*j
        footprint=[(x,-z,j*160) for x,z in arc(r,0)]
        ext(footprint,(0,0,160),'Bac '+str(j+1))
    layer('08 - Vien vom',(232,186,113))
    for r,w,t in [(1160,42,65),(1100,48,95),(1030,30,120)]:
        band(r,w,3000,800,-t,t,'Vien cua')
    for r,w,t in [(1945,55,180),(1880,78,190),(1610,52,196)]:
        panel(arc(r,8300)+arc(r-w,8300)[::-1],-t,t,'Cung dinh')
    def bell(r):
        path=[(r,8300),(r+15,7800),(r+60,7230),(r+154,6670),(r+368,6070),(r+680,5560),(r+1000,5100),(r+1220,4730),(r+1290,4500),(r+1290,640)]
        for j in range(3):
            pts=[path[0]]
            for a,b in zip(path,path[1:]):
                for t in [.25,.75]:
                    pts.append(tuple((1-t)*u+t*v for u,v in zip(a,b)))
            path=pts+[path[-1]]
        return path[::-1]+arc(r,8300)[1:-1]+[(-x,z) for x,z in path]
    for r,w,t in [(530,40,68),(475,46,95),(412,38,120)]:
        panel(bell(r)+bell(r-w)[::-1],-t,t,'Vien chu doc')
    note('arches')
    layer('09 - Chu KARAOKE',(245,194,93))
    for row in range(2):
        for i,ch in enumerate('KARAOKE'):
            angle=(i-3)*.351 if row else 0
            pl=G.Plane(P.Origin,G.Vector3d(cos(angle),0,-sin(angle)),G.Vector3d(sin(angle),0,cos(angle)))
            id=rs.AddText(ch,pl,480 if row else 333,'Arial Black',1)
            curves=rs.ExplodeText(id,True)
            bbox=rs.BoundingBox(curves,pl,False)
            width=bbox[1].X-bbox[0].X
            height=bbox[3].Y-bbox[0].Y
            x,z=(2183*sin(angle),8300+2183*cos(angle)) if row else (0,8040-520*i)
            rs.MoveObjects(curves,P(x,-275 if row else -145,z)-pl.PointAt((bbox[0].X+bbox[1].X)/2,(bbox[0].Y+bbox[3].Y)/2))
            factor=(476 if row else 330)/height
            rs.ScaleObjects(curves,(x,-275 if row else -145,z),(factor,factor,factor))
            faces=G.Brep.CreatePlanarBreps([rs.coercecurve(c) for c in curves],.01)
            for f in faces:
                add(f.Faces[0].CreateExtrusion(G.LineCurve(P.Origin,P(0,85 if row else 145,0)),True),ch)
            rs.DeleteObjects(curves)
    note('letters')

    for name in rs.LayerNames():
        ids=rs.ObjectsByLayer(name)
        if ids:
            box=rs.BoundingBox(ids)
            note((name,len(ids),str(box[0]),str(box[6])))
    rs.CurrentLayer('01 - Nen vom')
    rs.EnableRedraw(True)
    rs.CurrentView('Perspective')
    rs.ViewCameraTarget('Perspective',(10600,-25900,9300),(0,0,5300))
    rs.ViewDisplayMode('Perspective','Shaded')
    rs.ZoomExtents(view=None,all=True)
    if not rs.IsViewMaximized('Perspective'): rs.MaximizeRestoreView('Perspective')
    rs.ZoomExtents()
    rs.ShowGrid('Perspective',False)
    rs.ViewDisplayMode('Perspective','Shaded')
    for obj in sc.doc.Objects:
        obj.CreateMeshes(G.MeshType.Render,G.MeshingParameters.FastRenderMesh,False)
    sc.doc.Views.Redraw()
    if not os.path.exists(dest):
        sc.doc.Write3dmFile(dest,R.FileIO.FileWriteOptions())
    doc=R.FileIO.File3dm.Read(dest)
    note(('saved',doc.Objects.Count,len([o for o in doc.Objects if not o.Geometry.IsValid])))
    import System
    R.RhinoApp.Wait()
    pic=sc.doc.Views.ActiveView.CaptureToBitmap(System.Drawing.Size(1100,1000))
    pic.Save(tmp+'\\view2.png',System.Drawing.Imaging.ImageFormat.Png)
try:
    build()
except:
    note(traceback.format_exc())
finally:
    rs.EnableRedraw(True)
    log.close()

