# Rhino 8 reference for TRAN 304 only. Read README.md and work on a copy.
import Rhino as R,scriptcontext as sc,os,traceback,collections,math
from Rhino.Geometry import *
doc=sc.doc
log=open(os.path.splitext(__file__)[0]+'.log','w')
def say(*args):log.write(' '.join(map(str,args))+'\n');log.flush()
def layer(o):return doc.Layers[o.Attributes.LayerIndex].Name
def geo(o):
 g=o.Geometry
 return g.ToBrep(True) if isinstance(g,Extrusion) else g
def center(o):return o.Geometry.GetBoundingBox(True).Center
def xyz(p):return tuple(round(q,2) for q in (p.X,p.Y,p.Z))
def holes(g):return [e.TryGetCircle(.01)[1] for e in g.Edges if e.IsCircle(.01)]
try:
    assert doc.Name=='TRAN 304.3dm'
    objs=[o for o in doc.Objects if not o.IsHidden and isinstance(o.Geometry,(Brep,Extrusion))]
    mi=sorted([o for o in objs if layer(o)=='MICA TRONG'],key=lambda o:center(o).Y)
    ss=[o for o in objs if layer(o)=='INOX_TRANG']
    tt=[o for o in objs if layer(o) in ['0','SAT_SON_TRANG','SAT SON TRANG'] and len(holes(geo(o)))==4]
    def near(ls,p):return min(ls,key=lambda a:center(a).DistanceTo(p))
    def group(m):
     s=near(ss,center(m))
     cs=holes(geo(s))
     t=near(tt,cs[0].Center)
     return m,s,t
    def box(o):return o.Geometry.GetBoundingBox(True)
    def rect(o):
     b=box(o);return '%.3f %.3f %.3f %.3f %.2f'%(b.Min.X,b.Min.Y,b.Max.X-b.Min.X,b.Max.Y-b.Min.Y,b.Min.Z)
    flat=[o for o in doc.Objects if not o.IsHidden and center(o).X>155000]
    ms=sorted(mi[:17],key=lambda o:center(o).X)
    cat=[o for o in flat if layer(o)=='CAT']
    low=sorted([o for o in cat if center(o).Y<-37700 and box(o).Diagonal.Length>300 and box(o).Max.X-box(o).Min.X>15],key=lambda o:center(o).X,reverse=True)
    slots=sorted([o for o in cat if center(o).Y<-37700 and o.Geometry.GetType().Name=='PolylineCurve'],key=lambda o:center(o).X,reverse=True)
    def segs(c):return list(c.DuplicateSegments())
    upper=sorted([o for o in cat if center(o).Y>-37700 and box(o).Diagonal.Length>300 and box(o).Max.X-box(o).Min.X>15],key=lambda o:center(o).X,reverse=True)
    def sides(b):return [f for f in b.Faces if f.Loops.Count==4]
    from Rhino.Geometry.Intersect import Intersection as I
    def dist(c,p):return p.DistanceTo(c.PointAt(c.ClosestPoint(p)[1]))
    def coord(m):
     a,b,t=map(geo,group(m))
     h,k=holes(a);p=h.Center+(k.Center-h.Center)*.5;n=h.Plane.Normal
     e=min([e for e in a.Edges if e.GetLength()>20 and not e.IsCircle(.01)],key=lambda e:dist(e,h.Center))
     q=e.PointAt(e.ClosestPoint(h.Center)[1])
     down=q-h.Center;down.Unitize()
     return a,b,t,p,n,down,e
    def bump(edge,p,down):
     c=edge.DuplicateCurve();t=c.ClosestPoint(p)[1]
     mid=c.GetLength(Interval(c.Domain.T0,t));length=c.GetLength()
     assert min(mid,length-mid)>21
     pars=[c.LengthParameter(mid+s)[1] for s in [-20,-7,7,20]]
     a,b,d,e=pars
     def sweep(i,j,h,k):
      v=c.PointAt(i)+down*h;w=c.PointAt(j)+down*k
      return Curve.CreateControlPointCurve([v,v+c.TangentAt(i)*6,w-c.TangentAt(j)*6,w],3)
     core=c.Trim(b,d);core.Translate(down*5)
     return [c.Trim(c.Domain.T0,a),sweep(a,b,0,5),core,sweep(d,e,5,0),c.Trim(e,c.Domain.T1)]
    def panel(loops):
     res=Brep.CreatePlanarBreps(loops,.001)
     assert len(res)==1
     return res[0]
    def join(parts):
     res=Brep.JoinBreps(parts,.001)
     assert len(res)==1 and res[0].IsValid and res[0].IsManifold
     return res[0]
    def build(m):
     a,b,t,p,n,d,e=coord(m)
     if p.Y>-27400:
      pair=min(ms,key=lambda k:abs(center(k).X-center(m).X))
      source=group(pair)[2]
      t=geo(source).DuplicateBrep()
      t.Transform(Transform.Mirror(Point3d(0,(center(m).Y+center(pair).Y)/2,0),Vector3d.YAxis))
     assert all(min(c.Center.DistanceTo(k.Center) for k in holes(b))<2.01 for c in holes(t))
     along=Vector3d.CrossProduct(n,d);along.Unitize()
     if along*(center(m)-p)<0:along=-along
     shift=d*3+along*1.5
     assert d.Z<-.85
     q=p+shift
     pieces=[];patch=[];rails=[]
     for f in a.Faces:
      if f.Loops.Count==2:
       j=min([tr.Edge for tr in f.OuterLoop.Trims if tr.Edge.GetLength()>20],key=lambda j:dist(j,p))
       cs=bump(j,p,d)
       rails.append(cs)
       seg=[tr.Edge.DuplicateCurve() for tr in f.OuterLoop.Trims if tr.Edge.EdgeIndex!=j.EdgeIndex]+cs
       outline=Curve.JoinCurves(seg,.001)
       assert len(outline)==1 and outline[0].IsClosed
       hole=next(l.To3dCurve() for l in f.Loops if l.LoopType==BrepLoopType.Inner)
       hole.Translate(shift)
       pieces.append(panel([outline[0],hole]))
       if j.EdgeIndex==e.EdgeIndex:
        vec=n*(8 if (p-e.PointAtStart)*n>0 else -8)
        patch=[Surface.CreateExtrusion(c,vec).ToBrep() for c in cs]
      elif e.EdgeIndex not in f.AdjacentEdges():
       face=f.DuplicateFace(False)
       if any(a.Edges[k].IsCircle(.01) for k in f.AdjacentEdges()):face.Translate(shift)
       pieces.append(face)
     x,y=rails
     if x[0].PointAtStart.DistanceTo(y[0].PointAtStart)>10:
      y.reverse()
      for s in y:s.Reverse()
     patch=[NurbsSurface.CreateRuledSurface(j,k).ToBrep() for j,k in zip(x,y)]
     A=join(pieces+patch)
     if A.SolidOrientation==BrepSolidOrientation.Inward:A.Flip()
     assert A.IsSolid and 900<A.GetVolume()-a.GetVolume()<1250
     faces=[]
     for f in b.Faces:
      if f.Loops.Count!=4:faces.append(f.DuplicateFace(False));continue
      loops=[f.OuterLoop.To3dCurve()]
      for l in f.Loops:
       if l.LoopType==BrepLoopType.Inner:
        c=l.To3dCurve()
        if c.GetBoundingBox(True).Center.DistanceTo(p)<16:c.Translate(shift)
        loops.append(c)
      faces.append(panel(loops))
     B=join(faces)
     assert abs(b.GetArea()-B.GetArea())<.1
     for g,z,num in [(A,4,2),(B,15,6)]:
      assert len(holes(g))==num
      for sign in [-1,1]:
       assert any(h.Center.DistanceTo(q+n*(sign*z))<.001 and abs(h.Radius-3)<.001 for h in holes(g))
     for h in holes(b):
      if h.Center.DistanceTo(p)>16:assert any(k.Center.DistanceTo(h.Center)<.001 for k in holes(B))
     def gap(g,r,z):
      return min(dist(edge,r+n*(sign*z)) for sign in [-1,1] for edge in g.Edges if not edge.IsCircle(.01) and abs((edge.PointAtEnd-edge.PointAtStart)*n)<.01)-3
     def margin(g,r):
      return min(dist(f.OuterLoop.To3dCurve(),r+n*(sign*15)) for sign in [-1,1] for f in sides(g))-3
     before=margin(b,p);after=margin(B,q)
     clearance=min(pt.DistanceTo(t.ClosestPoint(pt)) for pt in [q+n*z for z in range(-15,16)])-3
     say('edge %.2f -> %.2f mica %.2f bracket %.2f'%(before,after,gap(A,q,4),clearance))
     assert after>before+2.8 and gap(A,q,4)>5.8 and clearance>2.5
     for obj in [B,t]:
      for face in patch[1:4]:
       ok,cc,pts=I.BrepBrep(face,obj,.001)
       assert ok and not cc and not pts
     return A,B,p,q,shift
    def inside(c,p):return c.Contains(p,Plane.WorldXY,.001)==PointContainment.Inside
    def align(f,o,last):
     target=o.Geometry;src=f.OuterLoop.To3dCurve()
     norm=f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid)
     edges=[tr.Edge for tr in f.OuterLoop.Trims]
     matches=[(e,d) for e in edges for d in segs(target) if abs(e.GetLength()-d.GetLength())<.03 and (not last or abs(e.GetLength()-28.906)<.01)]
     e,d=max(matches,key=lambda ed:ed[0].GetLength())
     opts=[]
     for a,b in [(d.PointAtStart,d.PointAtEnd),(d.PointAtEnd,d.PointAtStart)]:
      for sign in [1,-1]:
       orig=Plane(e.PointAtStart,e.PointAtEnd-e.PointAtStart,Vector3d.CrossProduct(norm,e.PointAtEnd-e.PointAtStart)*sign)
       dest=Plane(a,b-a,Vector3d.CrossProduct(Vector3d.ZAxis,b-a))
       tr=Transform.PlanarProjection(Plane.WorldXY)*Transform.PlaneToPlane(orig,dest)
       c=src.DuplicateCurve();c.Transform(tr)
       score=sum(dist(target,c.PointAtNormalizedLength(j/16.)) for j in range(16))
       opts.append((score,tr,c))
     score,tr,c=min(opts,key=lambda a:a[0])
     assert score<.12,score
     return tr
    def circle(p):return Circle(Plane(p,Vector3d.ZAxis),3).ToNurbsCurve()
    upper=[o for o in upper if center(o).Y<-35000]
    assert len(cat)==476 and len(upper)==len(low)==68 and len(mi)==34
    changes={}
    def micatr(m,side,basept):
     a=geo(m)
     f=next(f for f in a.Faces if f.Loops.Count==2)
     c=f.OuterLoop.To3dCurve()
     h=next(tr.Edge.TryGetCircle(.01)[1] for l in f.Loops if l.LoopType==BrepLoopType.Inner for tr in l.Trims)
     j=max([e for e in a.Edges if abs(e.GetLength()-10)<.001 and e.IsLinear(.001)],key=lambda e:e.PointAtStart.Z)
     n=f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid)
     v=j.PointAtStart-h.Center
     tr=Transform.PlaneToPlane(Plane(h.Center,Vector3d.CrossProduct(v,n),v),Plane.WorldXY)
     c.Transform(tr);c.Transform(Transform.PlanarProjection(Plane.WorldXY))
     samples=[c.PointAtNormalizedLength(i/100.) for i in range(100)]
     def width(j):
      ang=math.radians(j);co=math.cos(ang);si=math.sin(ang)
      xx=[p.X*co-p.Y*si for p in samples]
      return max(xx)-min(xx)
     rot=min(range(-25,26),key=width)
     c.Rotate(math.radians(rot),Vector3d.ZAxis,Point3d.Origin)
     bb=c.GetBoundingBox(True)
     tr=Transform.Rotation(math.radians(rot),Vector3d.ZAxis,Point3d.Origin)*Transform.PlanarProjection(Plane.WorldXY)*tr
     if (bb.Center.X<0)!=(side=='B'):tr=Transform.Mirror(Point3d.Origin,Vector3d.XAxis)*tr
     return Transform.Translation(basept-Point3d.Origin)*tr
    def flatten(m,i,side,A,B,p,q,shift):
     s=group(m)[1]
     a=geo(m);b=geo(s)
     changes[m.Id]=A;changes[s.Id]=B
     arr=low if side=='A' else upper
     for f,j in zip(sorted(sides(b),key=lambda f:-f.OuterLoop.To3dCurve().GetLength()),[1,3]):
      o=arr[4*i+j]
      tr=align(f,o,i==16)
      pt=Point3d(p);pt.Transform(tr)
      new=Point3d(q);new.Transform(tr)
      target=min(circs,key=lambda k:center(k).DistanceTo(pt))
      assert center(target).DistanceTo(pt)<.002 and dist(o.Geometry,new)>9
      changes[target.Id]=circle(new)
     key='304_MICA_'+str(i+1)+side
     outline,hole=sorted([o for o in cat if o.Attributes.Name==key],key=lambda o:-o.Geometry.GetLength())
     f=next(f for f in a.Faces if f.Loops.Count==2)
     tr=micatr(ms[i],side,center(hole))
     if side=='B':tr=tr*Transform.Mirror(Point3d(0,(sum(hh.Center.Y for hh in holes(geo(ms[i])))*.5+p.Y)*.5,0),Vector3d.YAxis)
     prev=f.OuterLoop.To3dCurve();prev.Transform(tr)
     assert max(dist(outline.Geometry,prev.PointAtNormalizedLength(k/30.)) for k in range(30))<.005
     pt=Point3d(p);pt.Transform(tr);new=Point3d(q);new.Transform(tr)
     assert center(hole).DistanceTo(pt)<.1
     new=center(hole)+(new-pt)
     target=min([face for face in A.Faces if face.Loops.Count==2],key=lambda face:abs((face.OuterLoop.To3dCurve().PointAtStart-f.OuterLoop.To3dCurve().PointAtStart)*f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid)))
     c=target.OuterLoop.To3dCurve()
     c.Transform(tr)
     assert c.IsClosed and c.IsValid and not I.CurveSelf(c,.001).Count and inside(c,new) and dist(c,new)>8.8
     changes[outline.Id]=c;changes[hole.Id]=circle(new)
    circs=[o for o in cat if o.Geometry.IsCircle(.01)]
    def process(i,side):
     m=(ms if side=='A' else sorted(mi[17:],key=lambda o:center(o).X))[i]
     flatten(m,i,side,*build(m))
    for i in range(17):
     for side in 'AB':process(i,side)
    assert len(changes)==204
    say('ready',len(changes))
    def checkflat(curves):
     assert len(curves)==476 and sum(c.IsCircle(.01) for c in curves)==238
     boxes=[c.GetBoundingBox(True) for c in curves]
     for i,c in enumerate(curves):
      assert c.IsValid and c.IsClosed and c.IsPlanar(.001)
      if not c.IsCircle(.01):assert I.CurveSelf(c,.001).Count==0
      for j in range(i):
       if BoundingBox.Intersection(boxes[i],boxes[j]).IsValid:
        assert I.CurveCurve(c,curves[j],.001,.001).Count==0,(i,j)
    checkflat([changes.get(o.Id,o.Geometry) for o in cat])
    say('flat ok')
    orig=[]
    serial=doc.BeginUndoRecord('TRAN 304 - Mica D6')
    try:
     for key,g in changes.items():
      obj=doc.Objects.FindId(key)
      orig.append((key,obj.Geometry.Duplicate()))
      assert doc.Objects.Replace(key,g)
     assert all(doc.Objects.FindId(key).Geometry.IsValid for key in changes)
     out=os.path.join(os.path.dirname(doc.Path),'TRAN 304 - MICA D6 V2.3dm')
     assert not os.path.exists(out)
     assert doc.Write3dmFile(out,R.FileIO.FileWriteOptions())
     check=R.FileIO.File3dm.Read(out)
     actual={o.Attributes.ObjectId:o.Geometry for o in check.Objects}
     assert all(actual[key].IsValid for key in changes)
     assert sum(actual[key].IsSolid for key in changes if isinstance(actual[key],Brep))==34
     checkflat([actual[o.Id] for o in cat])
     check.Dispose()
     say('verified',len(changes))
    except:
     for key,g in orig:doc.Objects.Replace(key,g)
     raise
    finally:
     if serial:doc.EndUndoRecord(serial)
     doc.Views.Redraw()

except: say(traceback.format_exc())
finally:log.close()
