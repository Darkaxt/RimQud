// Isolated native lifecycle fixture. No normal-profile installation or OS input.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using XRL;
using XRL.Core;
using XRL.World;
using GO=XRL.World.GameObject;
using Event=XRL.World.Event;

namespace RenderingTransplantProbe
{
    public static class LimblessFixture
    {
        static readonly JArray checks=new JArray();
        public static readonly HashSet<int> FocusIds=new HashSet<int>();
        static void Require(bool value,string message){if(!value)throw new InvalidOperationException(message);}
        static GO Give(GO o,string blueprint){GO item=GO.Create(blueprint);Require(o.ReceiveObject(item,NoStack:true),"Native give failed");return item;}
        static void Equip(GO o,GO item,string slot)
        {
            var p=o.Body.GetParts().Where(x=>x.Type==slot).OrderByDescending(x=>x.Primary).First();
            var e=Event.New("CommandEquipObject","Object",item,"BodyPart",p);e.SetSilent(true);e.SetParameter("EnergyCost",0);e.SetParameter("AutoEquipTry",1);
            bool accepted=o.FireEvent(e);
            if(!accepted || !o.Body.HasEquippedItem(item))ProbeRunner.Record("limbless-equip-failure.json",new{actor=o.BaseID,item=item.BaseID,blueprint=item.Blueprint,accepted,requestedSlot=p.Type,requestedLaterality=p.Laterality,failure=e.GetStringParameter("FailureMessage"),count=item.Count,inInventory=item.InInventory==o,equippedBy=item.Equipped==null?0:item.Equipped.BaseID,allEquipped=o.Body.GetParts().Where(x=>x.Equipped!=null).Select(x=>new{slot=x.Type,laterality=x.Laterality,id=x.Equipped.BaseID,blueprint=x.Equipped.Blueprint,count=x.Equipped.Count}).ToArray(),effects=o.Effects.Select(x=>x.GetType().FullName).ToArray(),holder=item.Holder==null?0:item.Holder.BaseID,actualSlots=o.Body.GetParts().Where(x=>x.Equipped==item).Select(x=>x.Type+":"+x.Laterality).ToArray()});
            Require(accepted && o.Body.HasEquippedItem(item),"Native equip failed: "+item.Blueprint);
        }
        static void Unequip(GO o,GO item)
        {
            var e=Event.New("CommandUnequipObject","Object",item,"BodyPart",o.Body.FindEquippedItem(item));e.SetSilent(true);e.SetFlag("NoStack",true);e.SetParameter("EnergyCost",0);
            Require(o.FireEvent(e) && !o.Body.HasEquippedItem(item),"Native unequip failed");
        }
        static void Clear(GO o){foreach(var i in o.Body.GetEquippedObjectsExceptNatural().ToArray())Unequip(o,i);}
        static void View(string phase,params GO[] objects)
        {
            GameplayProbe.RenderPhase("limbless-"+phase);
            checks.Add(new JObject{{"phase",phase},{"actors",new JArray(objects.Where(o=>o.Body!=null).Select(LimblessArt.Resolve))}});
            ProbeRunner.Record("limbless-checks.json",checks);
        }
        static Cell Open(Zone z,GO o,int start)
        {
            for(int i=start;i<2000;i++)
            {
                var c=z.GetCell(i%80,i/80);
                if(c.X<2 || c.X>77 || c.Y<2 || c.Y>22)continue;
                bool clear=true;
                foreach(string d in new[]{".","E","W","N","S","NE","NW","SE","SW"})
                {var p=d=="."?c:c.GetCellFromDirection(d);if(p.IsSolidFor(o) || p.Objects.Any(v=>v.HasPart("Combat")))clear=false;}
                if(clear)return c;
            }
            throw new InvalidOperationException("No native movement fixture space");
        }
        static GO Spawn(Zone z,string blueprint,int start)
        {
            var o=GO.Create(blueprint);var c=Open(z,o,start);c.AddObject(o);Clear(o);return o;
        }
        static void MoveAll(string label,GO o)
        {
            foreach(string d in new[]{"E","N","W","S"})
            {Require(o.Move(d,DoConfirmations:false,EnergyCost:0,Peaceful:true),"Native move failed: "+label+"/"+d);View(label+"-"+d,o);}
        }
        static string Outfit(GO o){return string.Join(";",o.Body.GetParts().Where(p=>p.Equipped!=null).Select(p=>p.Type+":"+p.Laterality+":"+p.Equipped.BaseID).OrderBy(x=>x));}
        static void VariantCoverage(Zone zone)
        {
            var subjects=new List<GO>();int index=0;
            foreach(var property in ((JObject)LimblessArt.Data["bodies"]).Properties().OrderBy(p=>p.Name,StringComparer.Ordinal))
            {
                var b=property.Value;string family=(string)b["family"],sex=(string)b["sex"];
                string blueprint=family=="human"?"Mehmet":family=="dromad"?"Tam":"Warden Yrame";
                var o=Spawn(zone,blueprint,2+(index%5)*10+80*(4+(index/5)*4));o.SetGender(sex);o.SetStringProperty("RimQudAppearanceV1:"+family+":"+sex,property.Name);
                var garments=LimblessArt.Data["garments"][property.Name] as JObject;
                if(garments!=null)foreach(var garment in garments.Properties())
                {string native=((JObject)LimblessArt.Data["native_items"]).Properties().Single(p=>(string)p.Value==garment.Name).Name;var item=Give(o,native);item.SplitFromStack();Equip(o,item,"Body");}
                var weapons=LimblessArt.Data["weapon_recipients"][property.Name] as JArray;
                if(weapons!=null)
                {string key=weapons.Select(v=>(string)v).First(v=>v!="steel-war-hammer-two-handed");string native=((JObject)LimblessArt.Data["native_items"]).Properties().Single(p=>(string)p.Value==key).Name;var item=Give(o,native);item.SplitFromStack();Equip(o,item,"Hand");}
                if(family=="human")Equip(o,Give(o,"Wide-brimmed Hat"),"Head");
                Require(LimblessArt.Resolve(o)["fallback"]==null,"Variant coverage fit failed: "+property.Name+" "+LimblessArt.Resolve(o));
                FocusIds.Add(o.BaseID);subjects.Add(o);index++;
            }
            // Publish each newly spawned subject before its first move, so the
            // renderer observes the native starting position rather than
            // treating the first moved position as its initial south pose.
            View("variants-initial",subjects.ToArray());
            foreach(string direction in new[]{"E","N","W","S"})
            {
                foreach(var o in subjects)Require(o.Move(direction,DoConfirmations:false,EnergyCost:0,Peaceful:true),"Variant native move failed");
                View("variants-"+direction,subjects.ToArray());
            }
            foreach(var o in subjects)o.Target=XRLCore.Core.Game.Player.Body;
            View("variant-recipient-aims",subjects.ToArray());
            foreach(var o in subjects)o.Target=null;
            ProbeRunner.Record("limbless-variant-fixtures.json",new{variants=subjects.Select(o=>new{id=o.BaseID,variant=LimblessArt.Select(o),sex=o.GetGender().Name,family=LimblessArt.Family(o)}),facings=new[]{"east","north","west","south"},selection="Explicit native fixture properties enumerate the approved variants; ordinary runtime assignment remains seeded/persisted"});
        }
        public static void Run()
        {
            var core=XRLCore.Core;var game=core.Game;var player=game.Player.Body;var zone=player.CurrentZone;bool reveal=core.VisAllToggle;core.VisAllToggle=true;
            try
            {
                Clear(player);
                var pc=Open(zone,player,2+80*5);player.CurrentCell.RemoveObject(player);pc.AddObject(player);
                Require(LimblessArt.Family(player)=="human","Native pregen is not supported human");
                string originalGender=player.GetGender().Name;
                // The stock bootstrap pregen has no binary gender selection. The
                // isolated fixture explicitly exercises an eligible native player;
                // the resolver never guesses a body for an unsupported gender.
                player.SetGender("male");
                ProbeRunner.Record("limbless-fixture-identity.json",new{originalGender,testGender=player.GetGender().Name,nativeSetGender=true,scope="Isolated generated test player only"});
                string sex=player.GetGender().Name;string playerVariant=sex=="male"?"human-male-standard":"human-female-standard";
                player.SetStringProperty("RimQudAppearanceV1:human:"+sex,playerVariant);
                var human=Spawn(zone,"Mehmet",pc.X+4+80*pc.Y);var dromad=Spawn(zone,"Tam",pc.X+8+80*pc.Y);var sheep=Spawn(zone,"Warden Yrame",pc.X+12+80*pc.Y);
                var friendly=Spawn(zone,"WatervineFarmerJoppa",pc.X+16+80*pc.Y);
                foreach(var o in new[]{player,human,dromad,sheep})FocusIds.Add(o.BaseID);
                foreach(var o in new[]{player,human,dromad,sheep})Require(LimblessArt.Resolve(o)["fallback"]==null,"Bare actor failed: "+o.Blueprint+" "+LimblessArt.Resolve(o));
                View("bare",player,human,dromad,sheep);
                // Separate unchanged native donor for death and item-transfer coverage.
                var donor=Spawn(zone,"Mehmet",pc.X+20+80*pc.Y);var loot=Give(donor,"Iron Vinereaper");Equip(donor,loot,"Hand");View("before-native-death",donor);
                var corpse=donor.GetPart<XRL.World.Parts.Corpse>();Require(corpse!=null,"Native donor has no corpse generator");corpse.CorpseChance=100;
                var deathCell=donor.CurrentCell;int deadId=donor.BaseID,itemId=loot.BaseID;Require(donor.Die(Force:true),"Native death failed");View("native-death",player);
                var nativeCorpse=deathCell.Objects.Single(o=>o.GetStringProperty("SourceBlueprint")=="Mehmet");int corpseId=nativeCorpse.BaseID;
                ProbeRunner.Record("limbless-native-death.json",new{deadId,itemId,cellObjects=deathCell.Objects.Select(o=>new{id=o.BaseID,blueprint=o.Blueprint}),equipped=loot.Equipped!=null,inventory=loot.InInventory==null?0:loot.InInventory.BaseID});
                Require(loot.Equipped==null,"Dead actor retained equipped item");
                Require(player.TakeObject(loot,NoStack:true,Silent:true,EnergyCost:0),"Native loot transfer failed");Require(loot.BaseID==itemId && loot.InInventory==player && !deathCell.Objects.Contains(loot) && !player.Body.HasEquippedItem(loot),"Loot identity/holder/worn state wrong");View("loot-inventory",player);
                Equip(player,loot,"Hand");View("loot-reequipped",player);Require(player.Body.HasEquippedItem(loot),"Loot did not equip");
                var tunic=Give(human,"Woven Tunic");var hat=Give(human,"Wide-brimmed Hat");var sword=Give(human,"Iron Vinereaper");var hammer=Give(human,"Steel War Hammerth");
                View("inventory-only",human);
                Equip(human,tunic,"Body");Equip(human,hat,"Head");Equip(human,sword,"Hand");
                Equip(dromad,Give(dromad,"Cloth Robe"),"Body");Equip(dromad,Give(dromad,"Shillelagh"),"Hand");
                Equip(sheep,Give(sheep,"Chain Mail"),"Body");Equip(sheep,Give(sheep,"Vibro Blade"),"Hand");
                View("equipped-rest",human,dromad,sheep);
                foreach(var o in new[]{human,dromad,sheep})Require(LimblessArt.Resolve(o)["fallback"]==null,"Approved outfit fell back: "+o.Blueprint+" "+LimblessArt.Resolve(o));
                Require((string)LimblessArt.Resolve(human)["state"]=="rest","Seeing a friendly actor drew the weapon");
                Unequip(human,hat);View("hat-removed",human);Equip(human,hat,"Head");
                string old=tunic.Render.TileColor;tunic.Render.TileColor="&R";View("item-red",human);tunic.Render.TileColor=old;View("item-color-restored",human);
                MoveAll("human",human);MoveAll("player",player);MoveAll("dromad",dromad);MoveAll("sheeptaur",sheep);
                string originalVariant=LimblessArt.Select(player);player.SetGender("female");Require((string)LimblessArt.Resolve(player)["sex"]=="female","Native gender did not refresh body/head");View("player-female",player);
                player.SetGender("male");Require(LimblessArt.Select(player)==originalVariant,"Restoring native gender rerolled saved body");
                player.SetStringProperty("Species","dromad");Require(LimblessArt.Family(player)=="dromad" && (string)LimblessArt.Resolve(player)["family"]=="dromad","Native body family change did not refresh resolver");View("player-family-change",player);
                player.SetStringProperty("Species","human");Require(LimblessArt.Select(player)==originalVariant,"Restored body family lost persisted selection");View("player-family-restored",player);
                human.Target=friendly;View("target-east",human);Require((string)LimblessArt.Resolve(human)["state"]=="active-aim","Native target did not aim");
                foreach(string direction in new[]{"N","W","S"})
                {var c=human.CurrentCell.GetCellFromDirection(direction);friendly.CurrentCell.RemoveObject(friendly);c.AddObject(friendly);View("target-"+direction,human);}
                friendly.GetStat("Hitpoints").BaseValue=1000;int hp=friendly.Stat("Hitpoints");human.MeleeAttackWithWeapon(friendly,sword,Autohit:true,Autopen:true);
                Require(friendly.Stat("Hitpoints")<hp,"Native weapon attack caused no damage");View("native-melee",human,friendly);
                human.Target=null;friendly.Target=human;View("incoming-combat-carry",human);Require((string)LimblessArt.Resolve(human)["state"]=="drafted-carry","Native incoming combat did not carry");friendly.Target=null;
                View("disengaged",human);Require((string)LimblessArt.Resolve(human)["state"]=="rest","Native disengagement left stale pose");
                Unequip(human,sword);Equip(human,hammer,"Hand");human.Target=friendly;
                Require(human.Body.GetParts().Count(p=>p.Equipped==hammer)==2,"Native real two-slot item did not occupy both hands");
                Require(((JArray)LimblessArt.Resolve(human)["items"]).Count(v=>(int)v["id"]==hammer.BaseID)==1,"Two-slot item duplicated");View("two-handed",human);
                foreach(string direction in new[]{"E","N","W","S"})
                {var c=human.CurrentCell.GetCellFromDirection(direction);friendly.CurrentCell.RemoveObject(friendly);c.AddObject(friendly);View("two-handed-"+direction,human);}
                human.Target=null;Unequip(human,hammer);Equip(human,sword,"Hand");View("swapped-back",human);
                var shoes=Give(human,"Sandals");Equip(human,shoes,"Feet");Require(LimblessArt.Resolve(human)["fallback"]!=null,"Unsupported shoes rendered");View("footwear-withheld",human);Unequip(human,shoes);
                string key=LimblessArt.Select(human);var body=human.Body;body.GetFirstPart("Body").AddPart("Arm");Require(LimblessArt.Resolve(human)["fallback"]!=null,"Changed native topology used stale art");View("mutated-topology-fallback",human);
                // Repeat player equip after all combat and topology changes,
                // preserving the original failing order as a regression case.
                Unequip(player,loot);Equip(player,loot,"Hand");View("late-player-reequip",player);
                int playerId=player.BaseID;string savedVariant=LimblessArt.Select(player),savedOutfit=Outfit(player);int savedFacing=player.GetIntProperty("RimQudFacingV1");
                var savedNpcs=new[]{human,dromad,sheep}.ToDictionary(o=>o.BaseID,o=>new[]{LimblessArt.Select(o),Outfit(o)});
                var save=game.SaveGame("RimQudLimblessStage2");if(save!=null)save.GetAwaiter().GetResult();
                Require(File.Exists(game.GetCacheDirectory("RimQudLimblessStage2.sav.gz")),"Native save missing");
                var loaded=XRLGame.LoadCurrentGame("RimQudLimblessStage2");Require(loaded!=null,"Native load failed");player=loaded.Player.Body;
                Require(player.BaseID==playerId && LimblessArt.Select(player)==savedVariant && Outfit(player)==savedOutfit && player.GetIntProperty("RimQudFacingV1")==savedFacing,"Native load changed body/outfit/facing identity");View("loaded",player);
                var objects=Enumerable.Range(0,2000).SelectMany(i=>player.CurrentZone.GetCell(i%80,i/80).Objects).ToArray();
                foreach(var pair in savedNpcs){var o=objects.Single(x=>x.BaseID==pair.Key);Require(LimblessArt.Select(o)==pair.Value[0] && Outfit(o)==pair.Value[1],"Loaded NPC identity/outfit changed");}
                Require(objects.Any(o=>o.BaseID==corpseId) && loot.BaseID==itemId,"Native corpse or loot identity missing");
                var home=player.CurrentCell;var away=loaded.ZoneManager.GetZone("JoppaWorld.11.22.1.1.11");var awayCell=Open(away,player,160);
                home.RemoveObject(player);awayCell.AddObject(player);away.SetActive();core.UpdateGlobalChoices();View("zone-away",player);
                Require(LimblessArt.Select(player)==savedVariant,"Zone change rerolled body");awayCell.RemoveObject(player);home.AddObject(player);home.ParentZone.SetActive();core.UpdateGlobalChoices();View("zone-returned",player);
                Require(LimblessArt.Select(player)==savedVariant && Outfit(player)==savedOutfit,"Zone revisit changed body/outfit");
                VariantCoverage(player.CurrentZone);
                // Add a catalog entry after native persistence: existing selection must not reroll.
                var variants=(JObject)LimblessArt.Data["bodies"];var addition=(JObject)variants[playerVariant].DeepClone();variants.Add("000-new-eligible-variant",addition);
                Require(LimblessArt.Select(player)==savedVariant,"Appending a variant rerolled persisted actor");variants.Remove("000-new-eligible-variant");
                ProbeRunner.Record("limbless-result.json",new{nativeMovement=true,nativeEquip=true,multiSlotDeduplicated=true,nativeTargetStates=true,nativeSaveLoad=true,nativeZoneRevisit=true,nativeLootIdentity=itemId,nativeCorpseIdentity=corpseId,sourceHashChecks="Every loaded image verified; full library preservation requires the external verifier",playerId,savedVariant,savedOutfit,checks=checks.Count,normalProfile=false,unsupportedFootwear="withheld with truthful native fallback",nativeCorpse="Native corpse and native ground-drop ownership retained; no invented corpse equipment"});
            }
            finally{core.VisAllToggle=reveal;}
        }
    }
}
