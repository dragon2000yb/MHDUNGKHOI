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
    Z=Vector3d.ZAxis
    def axes(m):
     a,b,t=map(geo,group(m))
     sides=[f for f in t.Faces if f.Loops.Count==3]
     n=sides[0].NormalAt(sides[0].Domain(0).Mid,sides[0].Domain(1).Mid)
     x=Vector3d.CrossProduct(n,Z);x.Unitize()
     if x*(center(m)-center(group(m)[2]))<0:x=-x
     o=center(group(m)[2])
     return a,b,t,sides,n,x,o
    frames=[geo(g) for g in objs if layer(g)=='SAT SON TRANG' and box(g).Diagonal.X>2500]
    def details(m):
     a,b,t,fs,n,x,o=axes(m)
     base=[f.FaceIndex for f in t.Faces if f.Loops.Count==1 and all(t.Vertices[j].Location.Z<0 for j in [t.Edges[k].StartVertex.VertexIndex for k in f.AdjacentEdges()]+[t.Edges[k].EndVertex.VertexIndex for k in f.AdjacentEdges()])]
     edges=[e for e in t.Edges if any(j in base for j in e.AdjacentFaces())]
     floor=max(p.Z for e in edges for p in [e.PointAtNormalizedLength(k/50.) for k in range(51)])
     floor=max(floor,max(max(e.PointAtStart.Z,e.PointAtEnd.Z) for e in edges))
     rim=[e for e in edges if e.Valence==EdgeAdjacency.Naked]
     return a,b,t,fs,n,x,o,base,edges,floor,rim
    def join(cs):
     r=Curve.JoinCurves(cs,.001)
     assert len(r)==1
     return r[0]
    def panel(outer,inner=[]):
     assert outer.IsClosed
     res=Brep.CreatePlanarBreps([outer]+inner,.001)
     assert len(res)==1
     return res[0]
    def copy(c,tr):
     d=c.DuplicateCurve();assert d.Transform(tr);return d
    def build(m):
     a,b,t,fs,n,x,o,base,edges,h,rim=details(m)
     front=max(rim,key=lambda e:(e.PointAtNormalizedLength(.5)-o)*x)
     assert abs(front.GetLength()-26)<.01
     plane=Plane(Point3d(0,0,h),Z)
     proj=Transform.PlanarProjection(plane)
     weld=join([copy(e,proj) for e in rim if e.EdgeIndex!=front.EdgeIndex])
     def seat(pt):
      ok,cc,pts=I.CurveBrep(LineCurve(pt-5*x,pt+5*x),frames[0],.0001)
      assert pts
      return min(pts,key=lambda q:q.DistanceTo(pt))
     root=Curve.CreateInterpolatedCurve([seat(weld.PointAtNormalizedLength(k/24.)) for k in range(25)],3)
     error=max(pt.DistanceTo(frames[0].ClosestPoint(pt)) for pt in root.DivideEquidistant(1))
     assert error<.01,error
     sides3=[];walls=[];bends=[];flatcut=[];flatbores=[];lines=[]
     for f in fs:
      side=[tr.Edge for tr in f.OuterLoop.Trims]
      ends=[e for e in side if min(e.PointAtStart.Z,e.PointAtEnd.Z)<0 and max(e.PointAtStart.Z,e.PointAtEnd.Z)>0]
      assert len(ends)==2
      r,u=[max([e.PointAtStart,e.PointAtEnd],key=lambda p:p.Z) for e in sorted(ends,key=lambda e:(e.PointAtStart-o)*x)]
      pr=min([root.PointAtStart,root.PointAtEnd],key=lambda p:abs((p-r)*n))
      pu=Point3d(u.X,u.Y,h)
      bend=LineCurve(pr,pu);bends.append(bend)
      assert abs((pu-pr)*n)<.001
      seg=[e.DuplicateCurve() for e in side if min(e.PointAtStart.Z,e.PointAtEnd.Z)>0]+[LineCurve(pr,r),LineCurve(u,pu)]
      wall=join(seg);walls.append(wall)
      bore=[Circle(Plane(l.Trims[0].Edge.TryGetCircle(.01)[1].Center,n),3).ToNurbsCurve() for l in f.Loops if l.LoopType==BrepLoopType.Inner]
      sides3.append(panel(join([wall,bend]),bore))
     front=LineCurve(bends[0].PointAtEnd,bends[1].PointAtEnd)
     floor=panel(join(bends+[front,root]))
     caps=[f.DuplicateFace(False) for f in t.Faces if f.FaceIndex not in base and f.Loops.Count==1]
     joined=Brep.JoinBreps(sides3+[floor]+caps,.001)
     assert len(joined)==1
     g=joined[0]
     assert g.IsValid and g.IsManifold and len(holes(g))==4
     assert all(min(hh.Center.DistanceTo(c.Center) for hh in holes(g))<.001 for c in holes(t))
     assert all(abs(v.NormalAt(0,0)*Z)<.000001 for f in sides3 for v in f.Faces)
     origin=bends[0].PointAtEnd
     y=Vector3d.CrossProduct(Z,x)
     if y*(bends[1].PointAtEnd-origin)<0:y=-y
     tr=Transform.PlaneToPlane(Plane(origin,x,y),Plane.WorldXY)
     flatcut=[copy(c,tr) for c in [front,root]]
     for j,bend in enumerate(bends):
      line=copy(bend,tr);lines.append(line)
      tf=Transform.PlaneToPlane(Plane(bend.PointAtEnd,x,Z),Plane(line.PointAtEnd,Vector3d.XAxis,Vector3d.YAxis*(2*j-1)))
      flatcut.append(copy(walls[j],tf))
      flatbores.extend([copy(e.DuplicateCurve(),tf) for e in sides3[j].Edges if e.IsCircle(.001)])
     outline=join(flatcut)
     assert outline.IsClosed and outline.IsValid and not I.CurveSelf(outline,.001).Count
     assert len(flatbores)==4 and all(c.IsCircle(.001) and outline.Contains(c.GetBoundingBox(True).Center,Plane.WorldXY,.001)==PointContainment.Inside for c in flatbores)
     area=panel(outline,flatbores).GetArea()
     assert abs(area-floor.GetArea()-sum(v.GetArea() for v in sides3))<.01
     return g,outline,flatbores,lines,floor
    assert len(tt)==17 and len(mi)==34 and len(ss)==34 and len(low)==68 and len(cat)==476
    assert not any(158701<center(o).X<170930 and -32260<center(o).Y<-30890 for o in flat)
    sample=next(o for o in flat if isinstance(o.Geometry,TextEntity) and o.Geometry.PlainText=='1A')
    title=next(o for o in flat if isinstance(o.Geometry,TextEntity) and o.Geometry.PlainText=='X1')
    def label(src,txt,x,y):
     g=src.Geometry.Duplicate();g.PlainText=txt;g.Plane=Plane(Point3d(x,y,0),Z)
     g.TextHeight=.24 if src==sample else 1.65
     return g
    def hit(a,b):
     ok,cc,pp=I.BrepBrep(a,b,.001)
     return bool(cc or pp)
    def part(i):
     m=ms[i];other=sorted(mi[17:],key=lambda obj:center(obj).X)[i]
     a,b,t,fs,n,x,o=axes(m);am,bm,_=map(geo,group(other))
     y0=(sum(h.Center.Y for h in holes(a))+sum(h.Center.Y for h in holes(am)))/4
     cp=b.DuplicateBrep();cp.Transform(Transform.Mirror(Point3d(0,y0,0),Vector3d.YAxis))
     assert max(min(h.Center.DistanceTo(c.Center) for c in holes(bm)) for h in holes(cp))<.001
     g,c,bores,lines,floor=build(m)
     assert not hit(g,b) and not hit(floor,a) and hit(g,a)==hit(t,a)
     for k in range(0,225,2):
      test=floor.DuplicateBrep();test.Translate(-x*k)
      assert not hit(test,b) and not hit(test,a)
     assert all(abs(line.PointAtStart.Y-line.PointAtEnd.Y)<.001 for line in lines)
     assert abs(lines[1].PointAtEnd.Y-26)<.001
     assert all(abs(crv.TryGetCircle(.001)[1].Radius-3)<.001 for crv in bores)
     cx=(center(low[4*i]).X+center(low[4*i+3]).X)/2.
     for side in ['A','B']:
      code=str(i+1)+side
      name='304_TON_'+code
      shift=Transform.Translation(cx+18-c.GetBoundingBox(True).Min.X,-31375-13,0)
      if side=='B':shift=Transform.Mirror(Point3d(cx,0,0),Vector3d.XAxis)*shift
      crvs=[copy(r,shift) for r in [c]+bores+lines]
      ext=crvs[0].GetBoundingBox(True)
      assert ext.Min.X>158710 and ext.Max.X<170920 and ext.Min.Y>-31600 and ext.Max.Y<-31150
      for bb in boxes:assert not BoundingBox.Intersection(ext,bb).IsValid
      boxes.append(ext)
      pos=Point3d(-40,13,0);pos.Transform(shift)
      assert dist(crvs[0],pos)>18 and crvs[0].Contains(pos,Plane.WorldXY,.001)==PointContainment.Inside
      packs.append((name,crvs,label(sample,code,pos.X,pos.Y)))
     return group(m)[2].Id,g
    boxes=[];packs=[]
    edits=[part(i) for i in range(17)]
    assert len(set(k for k,g in edits))==17 and len(packs)==34
    say('planned',len(edits),len(packs))
    out=os.path.join(os.path.dirname(doc.Path),'TRAN 304 - TAY TON V3.3dm')
    assert not os.path.exists(out)
    ids={l.Name:l.Index for l in doc.Layers if l.Name in ['CAT','DIEM_CHAN','danh_dau']}
    created=[];backup=[];groups=[]
    def put(g,idx,name,grp):
     attr=R.DocObjects.ObjectAttributes();attr.LayerIndex=idx;attr.Name=name
     if grp>=0:attr.AddToGroup(grp)
     uid=doc.Objects.AddText(g,attr) if isinstance(g,TextEntity) else doc.Objects.AddCurve(g,attr)
     assert doc.Objects.FindId(uid)
     created.append(uid)
    serial=doc.BeginUndoRecord('TRAN 304 - Tay ton')
    try:
     for key,g in edits:
      backup.append((key,doc.Objects.FindId(key).Geometry.Duplicate()))
      assert doc.Objects.Replace(key,g)
     for name,crvs,tag in packs:
      grp=doc.Groups.Add(name);assert grp>=0
      groups.append(grp)
      for j,c in enumerate(crvs):put(c,ids['CAT' if j<5 else 'DIEM_CHAN'],name,grp)
      put(tag,ids['danh_dau'],name,grp)
     hdr=u'TAY T\u00d4N   -   17 C\u1eb6P A/B   -   CH\u1ea4N 90\u00b0   -   CH\u01afA TR\u1eea HAO'
     put(label(title,hdr,164820,-31830),0,'304_TON_TITLE',-1)
     put(LineCurve(Point3d(158701.211,-32020,0),Point3d(170939.673,-32020,0)),0,'304_TON_DIVIDER',-1)
     assert len(created)==274
     assert doc.Write3dmFile(out,R.FileIO.FileWriteOptions())
     check=R.FileIO.File3dm.Read(out)
     data={o.Attributes.ObjectId:o.Geometry for o in check.Objects}
     assert all(data[k].IsValid and len(holes(data[k]))==4 for k,g in edits)
     for i in range(34):
      parts=[data[uid] for uid in created[8*i:8*i+8]]
      assert all(c.IsValid and c.IsClosed for c in parts[:5])
      assert all(c.IsCircle(.001) for c in parts[1:5])
      assert all(c.IsLinear(.001) for c in parts[5:7])
      assert parts[7].PlainText==packs[i][2].PlainText
     check.Dispose()
     say('verified 17 brackets, 34 flat blanks, 136 holes, 68 bends')
    except:
     for key in created:doc.Objects.Delete(key,True)
     for key,g in backup:doc.Objects.Replace(key,g)
     for k in groups:doc.Groups.Delete(k)
     raise
    finally:
     if serial:doc.EndUndoRecord(serial)
     doc.Views.Redraw()

except: say(traceback.format_exc())
finally:log.close()
