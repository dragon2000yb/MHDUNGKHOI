using System;
using System.Collections.Generic;
using System.Linq;
using Rhino;
using Rhino.Geometry;
using Rhino.DocObjects;
using Rhino.Commands;
using Rhino.Input.Custom;
using Rhino.Display;
using Color=System.Drawing.Color;
using Eto.Forms;

namespace MH {
public sealed class Config : Dialog<bool> {
    readonly NumericStepper arm=Number(120,100,145),depth=Number(12,10,15),
        start=Number(34,24,52),stop=Number(43,36,80);
    readonly CheckBox preset=new CheckBox{Text="Dùng kích thước mẫu khi nhận diện được",Checked=true};
    readonly CheckBox hide=new CheckBox{Text="Ẩn inox và mica gốc sau khi dựng",Checked=true};
    public bool HideSources {get{return hide.Checked==true;}}
    static NumericStepper Number(double val,double min,double max){
        return new NumericStepper{MinValue=min,MaxValue=max,Value=val,DecimalPlaces=1,Increment=1,Width=100};
    }
    public Config(int count,int ignored){
        Title="MH Dựng Khối   /   0.2.1";
        Padding=new Eto.Drawing.Padding(18);
        Resizable=false;
        var layout=new DynamicLayout{Spacing=new Eto.Drawing.Size(15,9)};
        layout.AddRow(new Label{Text=String.Format("CÁNH INOX MICA    ·    {0} cặp    ·    {1} đối tượng bỏ qua",count,ignored)});
        layout.AddRow(new Label{Text="Inox theo bề rộng gốc     /     Mica 8 mm     /     Lỗ Ø6 mm"});
        var fields=new TableLayout{Spacing=new Eto.Drawing.Size(24,8)};
        fields.Rows.Add(new TableRow(new Label{Text="Chiều dài tay tôn (mm)"},arm));
        fields.Rows.Add(new TableRow(new Label{Text="Độ sâu chân mica (mm)"},depth));
        fields.Rows.Add(new TableRow(new Label{Text="Chừa đầu gốc rãnh (mm)"},start));
        fields.Rows.Add(new TableRow(new Label{Text="Chừa đầu ngoài rãnh (mm)"},stop));
        layout.AddRow(fields);
        layout.AddRow(preset);
        layout.AddRow(new Label{Text="Hai số chừa rãnh áp dụng cho cánh chưa có mẫu.\nBỏ chọn để áp dụng cho tất cả cánh."});
        layout.AddRow(hide);
        var cancel=new Button{Text="Hủy"};var accept=new Button{Text="Xem trước"};
        accept.Click+=(s,e)=>Close(true);cancel.Click+=(s,e)=>Close(false);
        DefaultButton=accept;AbortButton=cancel;
        layout.AddRow(new StackLayout{Orientation=Orientation.Horizontal,Spacing=10,Items={cancel,accept}});
        Content=layout;
    }
    public void Calculate(Fin fin){
        fin.Build(arm.Value,depth.Value,start.Value,stop.Value,preset.Checked==true);
    }
}
public class Pair {
    public Fin Fin;
    public Guid Steel,Mica;
}
public static class Builder {
    public static List<Pair> Match(Brep frame,Dictionary<Guid,Brep> items){
        var solids=items.Where(a=>a.Value!=null && a.Value.IsSolid && a.Value.IsValid).ToList();
        var boxes=solids.ToDictionary(a=>a.Key,a=>a.Value.GetBoundingBox(true));
        var candidates=new List<Pair>();
        foreach(var steel in solids){
            var width=Fin.WidthEdge(steel.Value);
            // The finished slot and both bracket offsets must fit inside the sleeve.
            if(width==null || !Fin.FitsSlot(width.GetLength()))continue;
            var bounds=boxes[steel.Key];
            bounds.Inflate(.01);
            foreach(var sheet in solids){
                if(sheet.Key==steel.Key || !BoundingBox.Intersection(bounds,boxes[sheet.Key]).IsValid)continue;
                Fin f;
                try{f=new Fin(steel.Value,sheet.Value,frame,width);}
                catch(InvalidOperationException){continue;}
                catch(ArgumentException){continue;}
                candidates.Add(new Pair{Fin=f,Steel=steel.Key,Mica=sheet.Key});
            }
        }
        // Never reuse a solid or silently resolve ambiguous pairs by selection order.
        var uses=candidates.SelectMany(p=>new[]{p.Steel,p.Mica}).GroupBy(id=>id).ToDictionary(g=>g.Key,g=>g.Count());
        return candidates.Where(p=>uses[p.Steel]==1 && uses[p.Mica]==1).ToList();
    }
    public static List<Pair> CompleteSelection(RhinoDoc doc,Guid frameId,Brep frame,Dictionary<Guid,Brep> selected){
        var bounds=selected.Values.Where(b=>b!=null && b.IsSolid).Select(b=>{
            var box=b.GetBoundingBox(true);box.Inflate(.01);return box;
        }).ToArray();
        var nearby=new Dictionary<Guid,Brep>(selected);
        foreach(var obj in doc.Objects.GetObjectList(ObjectType.Brep|ObjectType.Extrusion)){
            if(obj.Id==frameId || nearby.ContainsKey(obj.Id) || !obj.IsNormal || obj.IsReference ||
               !doc.Layers[obj.Attributes.LayerIndex].IsVisible || doc.Layers[obj.Attributes.LayerIndex].IsLocked)continue;
            var box=obj.Geometry.GetBoundingBox(false);
            if(bounds.Any(b=>BoundingBox.Intersection(b,box).IsValid))nearby.Add(obj.Id,Fin.ToBrep(obj.Geometry));
        }
        return Match(frame,nearby).Where(p=>selected.ContainsKey(p.Steel) || selected.ContainsKey(p.Mica)).ToList();
    }
    public static void Validate(List<Pair> pairs){
        for(int i=0;i<pairs.Count;i++)for(int j=0;j<i;j++)
            foreach(var a in pairs[i].Fin.Parts)foreach(var b in pairs[j].Fin.Parts)
                Fin.NoClash(a,b,String.Format("Cánh {0} và {1} giao nhau",i+1,j+1));
    }
    public static void Commit(RhinoDoc doc,List<Pair> pairs,bool hide){
        string[] tags={"INOX","MICA_8","TON"};
        Color[] colors={Color.Silver,Color.LightSkyBlue,Color.SandyBrown};
        string batch="MH_"+Guid.NewGuid().ToString("N").Substring(0,6);
        var added=new List<Guid>();var hidden=new List<Guid>();
        bool redraw=doc.Views.RedrawEnabled;
        try{
            doc.Views.RedrawEnabled=false;
            var layers=tags.Select((tag,k)=>doc.Layers.Add(batch+"_"+tag,colors[k])).ToArray();
            Fin.Check(layers.Min()>=0,"Không tạo được layer");
            int mat=doc.Materials.Add(new Material{Name=batch+"_Mica",DiffuseColor=colors[1],Transparency=.7});
            Fin.Check(mat>=0,"Không tạo được vật liệu");
            int index=0;
            foreach(var pair in pairs){
                string name=batch+"_C"+(++index).ToString("00");
                int group=doc.Groups.Add(name);
                Fin.Check(group>=0,"Không tạo được nhóm");
                for(int k=0;k<3;k++){
                    var attr=new ObjectAttributes{Name=name+"_"+tags[k],LayerIndex=layers[k]};
                    attr.SetUserString("MH.Source",pair.Steel.ToString());
                    attr.SetUserString("MH.Mica",pair.Mica.ToString());
                    attr.AddToGroup(group);
                    if(k==1){attr.MaterialIndex=mat;attr.MaterialSource=ObjectMaterialSource.MaterialFromObject;}
                    Guid id=doc.Objects.AddBrep(pair.Fin.Parts[k],attr);
                    Fin.Check(id!=Guid.Empty,"Không thêm được chi tiết");
                    added.Add(id);
                }
            }
            if(hide)foreach(var id in pairs.SelectMany(p=>new[]{p.Steel,p.Mica})){
                Fin.Check(doc.Objects.Hide(id,true),"Không ẩn được đối tượng gốc");
                hidden.Add(id);
            }
            RhinoApp.WriteLine("{0}  •  {1} cánh, {2} chi tiết. Ctrl+Z để hoàn tác.",batch,pairs.Count,added.Count);
        }catch{
            foreach(var id in hidden)doc.Objects.Show(id,true);
            foreach(var id in added)doc.Objects.Delete(id,true);
            throw;
        }finally{doc.Views.RedrawEnabled=redraw;doc.Views.Redraw();}
    }
}
[System.Runtime.InteropServices.Guid("a40be700-95a1-49b1-bafc-d98fce475210")]
public sealed class DungKhoi : Rhino.Commands.Command{
    public override string EnglishName{get{return "MHDungKhoi";}}
    static GetObject Picker(string prompt){
        var go=new GetObject{GroupSelect=false,SubObjectSelect=false,
            GeometryFilter=ObjectType.Brep|ObjectType.Extrusion|ObjectType.Surface};
        go.SetCommandPrompt(prompt);
        go.EnablePreSelect(false,true);return go;
    }
    protected override Result RunCommand(RhinoDoc doc,RunMode mode){
        try{
            Fin.Check(doc.ModelUnitSystem==UnitSystem.Millimeters,"Cần dùng tài liệu mm");
            Guid frameId;
            using(var pick=Picker("MH • Chọn thân khối chính tại mặt hàn tay tôn")){
                pick.Get();if(pick.CommandResult()!=Result.Success)return Result.Cancel;
                frameId=pick.Object(0).ObjectId;
            }
            doc.Objects.UnselectAll();
            var frame=Fin.ToBrep(doc.Objects.FindId(frameId).Geometry);
            Fin.Check(frame!=null,"Chọn thân khối dạng Brep hoặc extrusion");
            var items=new Dictionary<Guid,Brep>();
            using(var pick=Picker("MH • Quét cả inox và mica gốc, rồi Enter")){
                pick.GetMultiple(1,0);if(pick.CommandResult()!=Result.Success)return Result.Cancel;
                foreach(var r in pick.Objects())if(r.ObjectId!=frameId)items[r.ObjectId]=Fin.ToBrep(r.Object().Geometry);
            }
            doc.Objects.UnselectAll();doc.Views.Redraw();
            var pairs=Builder.Match(frame,items);
            if(pairs.Count==0)pairs=Builder.CompleteSelection(doc,frameId,frame,items);
            Fin.Check(pairs.Count>0,"Không tìm thấy cặp. Chọn thân sát gốc cánh, rồi quét cả inox và mica gốc cùng mặt phẳng giữa.");
            foreach(var pair in pairs)
                RhinoApp.WriteLine("MH • Inox {0:0.###} mm, mica {1:0.###} → 8 mm",pair.Fin.Width,pair.Fin.SourceThickness);
            bool hide;
            int picked=pairs.Sum(p=>(items.ContainsKey(p.Steel)?1:0)+(items.ContainsKey(p.Mica)?1:0));
            using(var ui=new Config(pairs.Count,items.Count-picked)){
                if(picked<2*pairs.Count)ui.Title+="  •  Tự ghép thêm "+(2*pairs.Count-picked)+" chi tiết";
                if(!ui.ShowModal(Rhino.UI.RhinoEtoApp.MainWindow))return Result.Cancel;
                hide=ui.HideSources;
                for(int i=0;i<pairs.Count;i++){
                    RhinoApp.WriteLine("MH • Kiểm tra cánh {0}/{1}",i+1,pairs.Count);
                    try{ui.Calculate(pairs[i].Fin);}
                    catch(Exception e){throw new Exception("Cánh "+(i+1)+" ("+pairs[i].Steel+"): "+e.Message);}
                }
            }
            Builder.Validate(pairs);
            using(var display=new CustomDisplay(true)){
                var colors=new[]{Color.Cyan,Color.DeepSkyBlue,Color.Orange};
                foreach(var pair in pairs)for(int k=0;k<3;k++)
                    foreach(var edge in pair.Fin.Parts[k].Edges)display.AddCurve(edge.DuplicateCurve(),colors[k],2);
                doc.Views.Redraw();
                RhinoApp.WriteLine(String.Format("MH • {0} cánh theo mẫu, {1} cánh dùng số chừa nhập tay. Khoảng tâm vít {2:0.0}–{3:0.0} mm.",
                    pairs.Count(p=>p.Fin.Calibrated),pairs.Count(p=>!p.Fin.Calibrated),pairs.Min(p=>p.Fin.Pitch),pairs.Max(p=>p.Fin.Pitch)));
                using(var go=new GetOption()){
                    go.SetCommandPrompt("Xem trước "+pairs.Count+" cánh • chọn Build để dựng, Esc để hủy");
                    go.AddOption("Build");
                    if(go.Get()!=Rhino.Input.GetResult.Option)return Result.Cancel;
                }
            }
            Builder.Commit(doc,pairs,hide);return Result.Success;
        }catch(Exception ex){RhinoApp.WriteLine("MH • "+ex.Message);return Result.Failure;}
        finally{doc.Views.Redraw();}
    }
}
}
