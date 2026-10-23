// Stage2 appearance adapter. Qud alone owns anatomy, items, targeting and saves.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using ConsoleLib.Console;
using Newtonsoft.Json.Linq;
using UnityEngine;
using XRL;
using XRL.Core;
using XRL.World;
using GO=XRL.World.GameObject;
using CU=ConsoleLib.Console.ColorUtility;

namespace RenderingTransplantProbe
{
    public static class LimblessArt
    {
        public static bool Enabled {get{return Environment.GetEnvironmentVariable("QUDEXPERIMENT_ART")=="limbless";}}
        static JObject data;
        public static JObject Data {get{if(data==null)data=JObject.Parse(File.ReadAllText(Path.Combine(ProbeRunner.Root,"limbless-runtime.json")));return data;}}
        sealed class Seen {public GO Object;public string Signature;}
        static readonly Dictionary<int,Seen> seen=new Dictionary<int,Seen>();
        static readonly Dictionary<string,Texture2D> images=new Dictionary<string,Texture2D>();
        static readonly Dictionary<string,Texture2D> tinted=new Dictionary<string,Texture2D>();
        public static void BeginFrame(){if(Enabled)seen.Clear();}
        public static string Family(GO o)
        {
            if(o==null || o.Body==null)return null;
            string named=(string)Data["named_families"][o.Blueprint];if(named!=null)return named;
            string species=o.GetSpecies();return species=="human"?"human":species=="dromad"?"dromad":null;
        }
        public static string Kind(GO o){return Enabled && Family(o)!=null?"human":null;}
        static string PathOf(XRL.World.Anatomy.BodyPart p){return(p.ParentPart==null?"":PathOf(p.ParentPart)+">")+p.Type+"/"+p.VariantType+"/"+p.Laterality;}
        static Color Fore(GO o){return CU.colorFromChar(CU.ParseForegroundColor(string.IsNullOrEmpty(o.Render.TileColor)?o.Render.ColorString:o.Render.TileColor));}
        static Color Detail(GO o){return CU.colorFromChar(string.IsNullOrEmpty(o.Render.DetailColor)?'y':o.Render.DetailColor[0]);}
        static JArray RGBA(Color c){return new JArray(c.r,c.g,c.b,c.a);}
        static Color ColorOf(JToken v){return new Color((float)v[0],(float)v[1],(float)v[2],(float)v[3]);}
        public static string Select(GO o)
        {
            string family=Family(o),sex=o.GetGender().Name;if(family==null || (sex!="male" && sex!="female"))return null;
            string property="RimQudAppearanceV1:"+family+":"+sex;
            string selected=o.GetStringProperty(property);
            // Persisted selection wins over dictionary order, additions and outfit changes.
            if(selected!=null)return Data["bodies"][selected]!=null?selected:null;
            var candidates=((JObject)Data["bodies"]).Properties().Where(p=>(string)p.Value["family"]==family && (string)p.Value["sex"]==sex).Select(p=>p.Name).OrderBy(x=>x,StringComparer.Ordinal).ToArray();
            if(candidates.Length==0)return null;
            selected=(string)Data["named_variants"][o.Blueprint];
            if(selected==null || !candidates.Contains(selected))
            {
                string key=XRLCore.Core.Game.GetWorldSeed()+"/"+o.BaseID+"/"+family+"/"+sex+"/v1";
                using(var sha=SHA256.Create())
                {
                    byte[] hash=sha.ComputeHash(Encoding.UTF8.GetBytes(key));
                    uint value=(uint)hash[0]<<24|(uint)hash[1]<<16|(uint)hash[2]<<8|hash[3];selected=candidates[value%(uint)candidates.Length];
                }
            }
            o.SetStringProperty(property,selected);return selected;
        }
        public static JObject Resolve(GO o)
        {
            string variant=Select(o);if(variant==null)return new JObject{{"fallback","Unsupported family or sex"}};
            var b=Data["bodies"][variant];string sex=(string)b["sex"];
            var parts=o.Body.GetParts();
            var result=new JObject{{"instance",o.BaseID},{"variant",variant},{"family",Family(o)},{"sex",sex},{"anatomy",o.Body.Anatomy},{"topology",new JArray(parts.Select(PathOf).OrderBy(x=>x))},{"items",new JArray()}};
            result["player"]=o==XRLCore.Core.Game.Player.Body;
            result["nativePalette"]=new JObject{{"primary",RGBA(Fore(o))},{"detail",RGBA(Detail(o))}};
            if(o.Body.GetPartCount("Body")!=1 || o.Body.GetPartCount("Head")!=1 || o.Body.GetPartCount("Hand")!=2 || o.Body.GetPartCount("Arm")!=2 || o.HasEffect("Asleep") || o.HasEffect("Prone"))
                result["fallback"]="Unsupported native topology or posture";
            var items=(JArray)result["items"];
            foreach(var item in o.Body.GetEquippedObjectsExceptNatural().Distinct())
            {
                string key=(string)Data["native_items"][item.Blueprint];var occupied=parts.Where(p=>p.Equipped==item).ToArray();
                var entry=new JObject{{"id",item.BaseID},{"blueprint",item.Blueprint},{"key",key},{"slots",new JArray(occupied.Select(PathOf))},{"primary",RGBA(Fore(item))},{"detail",RGBA(Detail(item))}};items.Add(entry);
                if(key==null){result["fallback"]="No approved fit for native item: "+item.Blueprint;continue;}
                if(key=="wide-brimmed-hat")
                {if(!occupied.All(p=>p.Type=="Head"))result["fallback"]="Headgear occupies unsupported slot";}
                else if(Data["weapons"][key]!=null)
                {
                    if(!occupied.All(p=>p.Type=="Hand") || Data["weapon_recipients"][variant]==null || !((JArray)Data["weapon_recipients"][variant]).Any(x=>(string)x==key))result["fallback"]="No reviewed weapon recipient fit";
                    int hands=(int)Data["weapons"][key]["hand_count"];
                    if(occupied.Length!=hands)result["fallback"]="Native occupied-hand count differs from reviewed grip contract";
                }
                else if(Data["garments"][variant]?[key]==null || !occupied.All(p=>p.Type=="Body"))result["fallback"]="No reviewed garment recipient fit";
            }
            if(items.Count(x=>Data["weapons"][(string)x["key"]??""]!=null)>1)result["fallback"]="Dual wield requires its own reviewed fit";
            // Horns remain an actual native mutation/default item, never body pixels.
            result["horns"]=o.HasPart("Horns");
            GO target=o.Target;bool targetHere=target!=null && target.IsValid() && target.IsCombatObject() && target.CurrentCell!=null && target.CurrentZone==o.CurrentZone;
            result["state"]=targetHere?"active-aim":o.IsInCombat()?"drafted-carry":"rest";
            if(targetHere){result["target"]=target.BaseID;result["dx"]=target.CurrentCell.X-o.CurrentCell.X;result["dy"]=target.CurrentCell.Y-o.CurrentCell.Y;}
            return result;
        }
        public static bool Changed(int index){Seen s;return Enabled && seen.TryGetValue(index,out s) && Resolve(s.Object).ToString(Newtonsoft.Json.Formatting.None)!=s.Signature;}
        public static void Capture(GO o,JoppaCell c)
        {
            if(!Enabled || Kind(o)==null)return;
            JObject snapshot=Resolve(o);c.Limbless=snapshot;
            seen[c.X+80*c.Y]=new Seen{Object=o,Signature=snapshot.ToString(Newtonsoft.Json.Formatting.None)};
            if(snapshot["fallback"]!=null){c.Kind="original";c.ArtFallback=(string)snapshot["fallback"];return;}
            c.Kind="human";c.AssetFamily="limbless:"+(string)snapshot["variant"];
            c.Equipment=((JArray)snapshot["items"]).Select(v=>new EquippedAppearance{Instance=(int)v["id"],Blueprint=(string)v["blueprint"],Family=(string)v["key"],Color=ColorOf(v["primary"]),Detail=ColorOf(v["detail"])}).ToArray();
        }
        static Texture2D Image(string file)
        {
            Texture2D t;if(images.TryGetValue(file,out t))return t;
            byte[] bytes=File.ReadAllBytes(System.IO.Path.Combine((string)Data["source_root"],file));
            using(var sha=SHA256.Create())if(BitConverter.ToString(sha.ComputeHash(bytes)).Replace("-","").ToLowerInvariant()!=(string)Data["images"][file]["sha256"])throw new InvalidDataException("Changed approved art: "+file);
            t=new Texture2D(2,2,TextureFormat.RGBA32,false,true);if(!ImageConversion.LoadImage(t,bytes))throw new InvalidDataException(file);
            t.wrapMode=TextureWrapMode.Clamp;t.filterMode=UnityEngine.FilterMode.Bilinear;images[file]=t;return t;
        }
        public static Texture2D Texture(string key){return tinted[key];}
        static string Tint(string file,Color primary,Color detail,string primaryMask=null,string detailMask=null,string ownership=null)
        {
            string key=file+"|"+primary+"|"+detail+"|"+primaryMask+"|"+detailMask+"|"+ownership;if(tinted.ContainsKey(key))return key;
            var source=Image(file);var values=source.GetPixels();var pm=primaryMask==null?null:Image(primaryMask).GetPixels();var dm=detailMask==null?null:Image(detailMask).GetPixels();var own=ownership==null?null:Image(ownership).GetPixels();
            for(int i=0;i<values.Length;i++)
            {
                float d=dm==null?0:dm[i].r*dm[i].a,p=pm==null?1-d:pm[i].r*pm[i].a;
                Color color=p+d>0?Color.Lerp(primary,detail,d/(p+d)):primary;values[i]*=color;
                if(own!=null)values[i].a*=1-own[i].r*own[i].a;
            }
            var t=new Texture2D(source.width,source.height,TextureFormat.RGBA32,false,true);t.SetPixels(values);t.Apply();t.wrapMode=TextureWrapMode.Clamp;t.filterMode=UnityEngine.FilterMode.Bilinear;tinted[key]=t;return key;
        }
        public sealed class Layer {public string Texture,Name;public double[] Matrix;public float Depth;public bool Mirror;}
        static double[] Identity(){return new double[]{1,0,0,1,0,0};}
        static double[] Affine(double angle,double scale,bool flip,double[] pivot,double[] center)
        {
            double rad=angle*Math.PI/180,c=Math.Cos(rad),s=Math.Sin(rad),sx=scale*(flip?-1:1);
            double a=c*sx,b=s*sx,cc=-s*scale,d=c*scale;return new[]{a,b,cc,d,center[0]-a*pivot[0]-cc*pivot[1],center[1]-b*pivot[0]-d*pivot[1]};
        }
        static double[] Point(double[] m,JToken p){return new[]{m[0]*(double)p[0]+m[2]*(double)p[1]+m[4],m[1]*(double)p[0]+m[3]*(double)p[1]+m[5]};}
        public static string ReportBodyTexture(JoppaCell c)
        {
            string f=c.Facing==0?"north":c.Facing==2?"south":"east";
            var v=Data["bodies"][(string)c.Limbless["variant"]]["views"][f];
            return Tint((string)v["image"],c.Display.Foreground,Color.white,null,(string)v["wool_mask"]);
        }
        public static List<Layer> Layers(JoppaCell c)
        {
            var s=c.Limbless;string variant=(string)s["variant"],sex=(string)s["sex"],f=c.Facing==0?"north":c.Facing==2?"south":"east";
            bool west=c.Facing==3;var b=Data["bodies"][variant];var v=b["views"][f];var layers=new List<Layer>();
            Action<string,string,double[],float,bool> add=(texture,name,m,depth,mirror)=>layers.Add(new Layer{Texture=texture,Name=name,Matrix=m,Depth=depth,Mirror=mirror});
            Color skin=c.Display.Foreground;
            add(Tint((string)v["image"],skin,c.Display.Detail,null,(string)v["wool_mask"]),"body:"+variant,Identity(),0,west);
            foreach(var item in (JArray)s["items"])
            {
                string key=(string)item["key"];var garment=Data["garments"][variant]?[key]?[f];if(garment==null)continue;
                add(Tint((string)garment["image"],ColorOf(item["primary"]),ColorOf(item["detail"]),(string)garment["primary"],(string)garment["detail"],(string)garment["ownership"]),"item:"+(int)item["id"]+":"+key,Identity(),.002f,west);
                if(garment["foreground"]!=null)add(Tint((string)garment["foreground"],skin,skin),"source-body-foreground",Identity(),.003f,west);
            }
            var attachment=v["head_attachment"]["lower_edge"];
            double nx=(double)attachment[0],ny=(double)attachment[1];var head=Data["heads"][sex]["views"][f];double hx=(double)head["pivot"][0],hy=(double)head["pivot"][1];var hm=((JArray)head["matrix"]).Select(x=>(double)x).ToArray();hm[4]+=nx-hx;hm[5]+=ny-hy;
            add(Tint((string)head["image"],skin,skin),"separate-head:"+sex,hm,.004f,west);
            foreach(string key in new[]{"wide-brimmed-hat","horns"})
            {
                var item=((JArray)s["items"]).FirstOrDefault(x=>(string)x["key"]==key);
                if(item==null && !(key=="horns" && (bool)s["horns"]))continue;
                var gear=Data["headgear"][sex][key][f];var gm=Identity();gm[4]=nx-hx;gm[5]=ny-hy;
                add(Tint((string)gear["full"],item==null?skin:ColorOf(item["primary"]),item==null?c.Display.Detail:ColorOf(item["detail"]),null,(string)gear["detail"]),"rear-headgear:"+key,gm,.0035f,west);
                add(Tint((string)gear["image"],item==null?skin:ColorOf(item["primary"]),item==null?c.Display.Detail:ColorOf(item["detail"]),null,(string)gear["detail"]),"headgear:"+key,gm,.005f,west);
            }
            string state=(string)s["state"];if(state=="rest")return layers;
            foreach(var item in (JArray)s["items"])
            {
                string key=(string)item["key"];var w=Data["weapons"][key];if(w==null)continue;
                double aim=state=="active-aim"?(Math.Atan2((double)s["dx"],-(double)s["dy"])*180/Math.PI+360)%360:west?217:143;
                double rad=aim*Math.PI/180;bool flip=aim>200 && aim<340;
                double x=state=="active-aim"?.4*Math.Sin(rad):c.Facing==1?.22:west?-.22:0;
                double z=state=="active-aim"?.4*Math.Cos(rad):c.Facing==0?-.11:-.22;
                double[] origin=((JArray)v["weapon_origin"]).Select(t=>(double)t).ToArray();if(west)origin[0]=(double)b["canvas"][0]-origin[0];
                var center=new[]{origin[0]+x*330,origin[1]-z*330};double native=aim-90+(flip?-180+65:-65);
                var nm=Affine(native,330,flip,new double[]{0,0},center);var g=w["rimworld_reference"]["grips"]["main"];var gp=new JArray((double)g[0],-(double)g[2]);var main=Point(nm,gp);
                double offset=(double)w["equipped_angle_offset"],angle=aim-90+(flip?-180-offset:offset);
                var m=Affine(angle,330/(double)w["world_pixels"],flip,((JArray)w["primary_grip"]).Select(t=>(double)t).ToArray(),main);
                var canonical=w["canonical_render"];float depth=c.Facing==0?-.004f:.008f;
                add(Tint((string)canonical["image"]["path"],ColorOf(item["primary"]),ColorOf(item["detail"]),(string)canonical["primary_mask"]["path"],(string)canonical["detail_mask"]["path"]),"weapon:"+(int)item["id"],m,depth,false);
                var hands=Data["hands"];var points=new List<double[]>{main};if(w["support_grip"].Type!=JTokenType.Null)points.Add(Point(m,w["support_grip"]));
                for(int i=0;i<points.Count;i++)add(Tint((string)hands["views"][f]["path"],skin,skin),"palm:"+i,Affine(0,330/(double)hands["world_pixels"],west,((JArray)hands["grip_pivot"]).Select(t=>(double)t).ToArray(),points[i]),depth+.001f,false);
            }
            return layers;
        }
        public static void Dispose(){foreach(var t in images.Values.Concat(tinted.Values))UnityEngine.Object.DestroyImmediate(t);images.Clear();tinted.Clear();}
    }
}
