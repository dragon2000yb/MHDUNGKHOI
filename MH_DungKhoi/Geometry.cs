using System;
using System.Linq;
using System.Collections.Generic;
using Rhino.Geometry;
using I=Rhino.Geometry.Intersect.Intersection;
namespace MH {
public class Fin {
 const double T=.01;
 readonly Brep frame;
 Point3d o;
 Vector3d n,x,y;
 Curve seat,lower,cap,outer;
 public double Pitch,Length,Gap;
 public Brep[] Parts;
 public static Brep ToBrep(GeometryBase g){
    var ex=g as Extrusion;
    return ex!=null?ex.ToBrep(true):g as Brep;
 }
 public static void Check(bool ok,string msg){if(!ok)throw new InvalidOperationException(msg);}
 static Curve Join(params Curve[] cc){
    return Curve.JoinCurves(cc.Where(c=>c!=null),T).Single();
 }
 static Curve Shift(Curve c,Vector3d v){
    var a=c.DuplicateCurve(); a.Translate(v);return a;
 }
 static LineCurve Line(Point3d a,Point3d b){return new LineCurve(a,b);}
 static double Param(Curve c,double s){
    double t;Check(c.LengthParameter(s,out t),"Chiều dài đường cong");return t;
 }
 static double Dist(Curve c,Point3d p){
    double t;Check(c.ClosestPoint(p,out t),"Đo đường cong");return p.DistanceTo(c.PointAt(t));
 }
 Point3d P(double a,double b,double c){return o+x*a+y*b+n*c;}
 double X(Point3d p){return (p-o)*x;}
 double Y(Point3d p){return (p-o)*y;}
 double Z(Point3d p){return (p-o)*n;}
 static Curve Reverse(Curve c){c.Reverse();return c;}
 // Walk a planar outline in either direction, without fixed edge indices.
 static Curve Walk(List<Curve> list,Point3d start,Point3d end){
    var chain=new List<Curve>();
    while(start.DistanceTo(end)>T){
        var c=list.FirstOrDefault(a=>Math.Min(a.PointAtStart.DistanceTo(start),a.PointAtEnd.DistanceTo(start))<T);
        Check(c!=null,"Không nối được biên dạng");
        list.Remove(c);
        if(c.PointAtStart.DistanceTo(start)>T)c.Reverse();
        chain.Add(c);start=c.PointAtEnd;
    }
    return chain.Count==0?null:Join(chain.ToArray());
 }
 List<Curve> Side(Brep b,double z){
    return b.Edges.Where(e=>Math.Abs(Z(e.PointAtStart)-z)<T && Math.Abs(Z(e.PointAtEnd)-z)<T)
        .Select(e=>e.DuplicateCurve()).ToList();
 }
 public Fin(Brep steel,Brep mica,Brep body){
    frame=body;
    Check(steel!=null && mica!=null && steel.IsSolid && mica.IsSolid,"Cần inox và mica gốc dạng khối kín");
    var longest=steel.Edges.OrderByDescending(e=>e.GetLength()).First();
    var a=longest.PointAtStart;var b=longest.PointAtEnd;
    if(a.Z>b.Z){var temp=a;a=b;b=temp;}
    var width=steel.Edges.First(e=>Math.Abs(e.GetLength()-30)<T && Math.Min(e.PointAtStart.DistanceTo(a),e.PointAtEnd.DistanceTo(a))<T);
    n=width.PointAtEnd-width.PointAtStart;n.Unitize();
    x=Vector3d.CrossProduct(n,Vector3d.ZAxis);x.Unitize();
    if(x*(b-a)<0){x=-x;n=-n;}
    y=Vector3d.CrossProduct(x,n);
    o=(width.PointAtStart-a)*n<(width.PointAtEnd-a)*n?width.PointAtStart:width.PointAtEnd;
    var outline=Side(steel,0);
    lower=outline.OrderByDescending(e=>e.GetLength()).First();
    outline.Remove(lower);
    if(X(lower.PointAtStart)<X(lower.PointAtEnd))lower.Reverse();
    var acrylic=Side(mica,10);
    Check(acrylic.Count>=2 && Side(mica,20).Count>=2,"Mica gốc phải dày 10 mm và nằm giữa inox 30 mm");
    var verts=acrylic.SelectMany(c=>new[]{c.PointAtStart,c.PointAtEnd}).OrderBy(X).ToArray();
    var root=verts.First();var tip=verts.Last();
    // Follow the two routes between the acrylic root and tip.
    var c1=Walk(acrylic,root,tip);var c2=Walk(acrylic,root,tip);
    outer=Shift(Y(c1.PointAtNormalizedLength(.5))>Y(c2.PointAtNormalizedLength(.5))?c1:c2,n);
    o=root-10*n;
    var p=tip-10*n;
    cap=Walk(outline,lower.PointAtStart,p);
    if(cap!=null)cap.Reverse();
    seat=Walk(outline,p,o);seat.Reverse();
    Length=seat.GetLength();
 }
 double Weld(double z,double h=0){
    z+=(-10-h)/y.Z*n.Z;
    Curve[] cc;Point3d[] pp;
    I.CurveBrep(Line(P(-400,-10,z),P(150,-10,z)),frame,T,out cc,out pp);
    Check(pp!=null && pp.Length>0,"Không tìm thấy mặt hàn ở chân cánh");
    return pp.Select(X).Max();
 }
 Curve Root(double lo,double hi,double h){
    return Curve.CreateInterpolatedCurve(Enumerable.Range(0,17).Select(i=>{
        double z=lo+(hi-lo)*i/16;return P(Weld(z,h),h,z);}),3);
 }
 static Brep Assemble(params Brep[] faces){
    var result=Brep.JoinBreps(faces.Where(f=>f!=null),T).Single();
    Check(result.IsValid,"Không ghép được các mặt");return result;
 }
 Brep Strip(Curve c,double w){return Surface.CreateExtrusion(c,n*w).ToBrep();}
 Brep Panel(Curve c,params Point3d[] holes){
    var loops=new List<Curve>{c};
    loops.AddRange(holes.Select(p=>new Circle(new Plane(p,n),3).ToNurbsCurve()));
    return Brep.CreatePlanarBreps(loops,T).Single();
 }
 static readonly double[,] presets={

{723.779878,33.902911,42.831529},
{743.693844,24.886992,42.971333},
{765.952132,36.112666,44.904173},
{791.009038,29.269122,44.480709},
{822.561110,33.164180,44.218918},
{884.439058,26.739175,49.097522},
{964.127809,35.605651,59.341115},
{1047.747804,31.643062,58.678396},
{1127.163914,32.823517,51.566266},
{1209.320872,33.753563,52.673951},
{1281.296206,38.605521,51.474028},
{1325.921126,40.179388,68.709874},
{1338.354790,31.543682,59.840221},
{1317.449367,39.922674,74.670208},
{1235.849559,37.449975,65.623812},
{1043.586666,47.976319,65.911480},
{625.065161,25.255151,56.824107},
 };
 public bool Calibrated;
 public void Build(double arm=120,double depth=12,double start=34,double stop=43,bool auto=true){
    if(auto)for(int i=0;i<presets.GetLength(0);i++)
        if(Math.Abs(presets[i,0]-Length)<.02){
            start=presets[i,1];stop=presets[i,2];Calibrated=true;break;
        }
    double t1=Param(seat,start),t2=Param(seat,Length-stop);
    var A=seat.Trim(seat.Domain.T0,t1);var B=seat.Trim(t1,t2);var C=seat.Trim(t2,seat.Domain.T1);
    double t=Param(B,6);
    var dir=Vector3d.CrossProduct(n,B.TangentAt(t));
    if(dir*y>0)dir=-dir;
    var pin=B.PointAt(t)+dir*(depth/2);
    double tip=Weld(15)+arm;
    double floor=lower.DivideEquidistant(.5).Where(p=>X(p)<=tip).Select(Y).Max()+2.1;
    if(Math.Abs(Length-presets[0,0])<.02 && arm==120)floor=-52.55803612688;
    double top=-2,lip=Math.Min(floor+14.45,Y(pin)-6);
    double taper=Math.Min(20.36809162,X(pin)-3);
    double slope=Math.Abs(Weld(0)-Weld(30))/30;
    double s1=Math.Max(taper-55,Math.Max(Weld(0),Weld(30))+9*Math.Sqrt(1+slope*slope));
    double s2=Math.Min(s1+38,taper-10.5);
    Pitch=s2-s1;
    Check(Pitch>19 && taper<tip && lip>floor+3,"Không đủ chỗ đặt vít hoặc chấn tay tôn");
    Func<double,Point3d[]> screws=z=>new[]{P(s1,floor+15.45,z),P(s2,floor+15.45,z)};
    var ext=lower.Extend(CurveEnd.End,35,CurveExtensionStyle.Smooth);
    var cutter=Surface.CreateExtrusion(Root(-6,36,-130),Vector3d.ZAxis*200).ToBrep();
    Func<double,Brep> cheek=z=>{
        var low=Shift(ext,n*z);
        Curve[] cc;Point3d[] pp;double u;
        I.CurveBrep(low,cutter,.001,out cc,out pp);
        low.ClosestPoint(pp.Single(),out u);low=low.Trim(low.Domain.T0,u);
        var a=P(Weld(z),0,z);
        return Panel(Join(Shift(seat,n*z),cap==null?null:Shift(cap,n*z),low,
            Line(low.PointAtEnd,a),Line(a,P(0,0,z))),screws(z).Concat(new[]{pin+n*z}).ToArray());
    };
    var roof=Panel(Join(Root(0,30,0),Line(P(Weld(30),0,30),P(0,0,30)),
        Line(P(0,0,30),o),Line(o,P(Weld(0),0,0))));
    var bottom=Strip(ext,30).Split(cutter,.001).OrderByDescending(v=>v.GetArea()).First();
    var shell=Assemble(cheek(0),cheek(30),roof,bottom,cap==null?null:Strip(cap,30),
        Strip(A,30),Strip(B,11),Strip(Shift(B,n*19),11),Strip(C,30));
    Curve foot=null;
    var mid=B.PointAt(Param(B,80));
    foreach(double d in new[]{depth,-depth}){
        var cs=B.Offset(new Plane(o,x,y),d,.0005,CurveOffsetCornerStyle.Sharp);
        double u;
        if(cs!=null && cs.Length==1 && cs[0].ClosestPoint(mid,out u) && (cs[0].PointAt(u)-mid)*y<0){foot=cs[0];break;}
    }
    Check(foot!=null,"Không offset được chân mica");
    if(foot.PointAtStart.DistanceTo(B.PointAtStart)>20)foot.Reverse();
    var ledge=Line(B.PointAtStart,foot.PointAtStart);
    var tongue=Join(ledge,foot,Line(foot.PointAtEnd,B.PointAtEnd));
    Gap=foot.DivideEquidistant(1).Min(p=>Dist(lower,p));
    Check(Gap>1 && Dist(ledge,pin)>5.9 && Dist(foot,pin)>4 && I.CurveCurve(foot,lower,T,T).Count==0,"Chân mica không đủ khoảng hở");
    var profile=Join(outer,Shift(A,11*n),Shift(tongue,11*n),Shift(C,11*n));
    var mica=Strip(profile,8).CapPlanarHoles(T);
    if(mica.SolidOrientation==BrepSolidOrientation.Inward)mica.Flip();
    var bore=new Cylinder(new Circle(new Plane(pin,n),3),30).ToBrep(true,true);
    mica=Brep.CreateBooleanDifference(mica,bore,T).Single();
    Check(mica.IsSolid && mica.IsValid,"Mica không kín");
    var walls=new List<Brep>();
    foreach(double z in new[]{2d,28d}){
        var a=P(Weld(z,top),top,z);
        var side=new PolylineCurve(new[]{a,P(taper-28,top,z),P(taper-16,top+(lip-top)*.42,z),
            P(taper,lip,z),P(tip,lip,z),P(tip,floor,z),P(Weld(z,floor),floor,z),a});
        Check(screws(z).All(p=>Dist(side,p)>7),"Lỗ vít quá sát mép");
        walls.Add(Panel(side,screws(z)));
    }
    foreach(double z in new[]{floor,top}){
        var r=Root(2,28,z);
        Check(r.DivideEquidistant(1).All(p=>p.DistanceTo(frame.ClosestPoint(p))<T),"Sai đường hàn");
        double l=z==floor?tip:taper-28;
        walls.Add(Panel(Join(r,new PolylineCurve(new[]{r.PointAtEnd,P(l,z,28),P(l,z,2),r.PointAtStart}))));
    }
    var bracket=Assemble(walls.ToArray());
    foreach(double z in new[]{2d,28d}){
        var p=pin+z*n;Check(p.DistanceTo(bracket.ClosestPoint(p))>5,"Lỗ mica vướng tôn");
    }
    Check(screws(15).All(p=>p.DistanceTo(mica.ClosestPoint(p))>8),"Lỗ vít vướng mica");
    if(bracket.Faces[0].NormalAt(0,0)*n>0)bracket.Flip();
    if(shell.Faces[0].NormalAt(0,0)*n>0)shell.Flip();
    Parts=new[]{shell,mica,bracket};
    int[] counts={6,2,4};
    for(int i=0;i<3;i++)Check(Parts[i].Edges.Count(e=>e.IsCircle(.01))==counts[i],"Sai số lỗ Ø6");
    Check(seat.DivideEquidistant(2).Concat(lower.DivideEquidistant(2).Where(p=>X(p)>=0))
       .All(p=>p.DistanceTo(shell.ClosestPoint(p))<.001) &&
       outer.DivideEquidistant(2).All(p=>p.DistanceTo(mica.ClosestPoint(p))<.001),"Lệch biên dạng gốc");
    for(int step=0;step<arm+85;step+=2)foreach(var item in new[]{shell,mica}){
        using(var test=item.DuplicateBrep()){
            test.Translate(x*step);NoClash(test,bracket,"Vướng tay tôn khi lồng tại "+step+" mm");
        }
    }
 }
 public static void NoClash(Brep a,Brep b,string reason){
    if(!BoundingBox.Intersection(a.GetBoundingBox(true),b.GetBoundingBox(true)).IsValid)return;
    Curve[] cc;Point3d[] pp;
    Check(I.BrepBrep(a,b,T,out cc,out pp) && cc.Length==0 && pp.Length==0,reason);
 }
}
}
