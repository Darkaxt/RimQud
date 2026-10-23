"""Present unmodified native captures; never manufacture a composite screenshot."""
from pathlib import Path
import argparse, html, json

def main():
    ap=argparse.ArgumentParser();ap.add_argument('run',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    frames=json.loads((a.run/'gameplay-frames.json').read_text());by={f['phase']:f for f in frames}
    fixtures=json.loads((a.run/'limbless-variant-fixtures.json').read_text())['variants']
    def pic(path,label,size=256,report=None):
        url='native-run/'+Path(path).name
        neutral='native-run/'+Path(report).name if report else url
        return f'<figure><a href="{neutral}"><img loading="lazy" src="{neutral}" data-native="{url}" data-report="{neutral}" width="{size}" alt="{html.escape(label)}"></a><figcaption>{html.escape(label)}</figcaption></figure>'
    def actor(frame,ident,label):
        c=next(c for c in frame['cells'] if c['instance']==ident)
        return pic(c['limblessProof']['image'],label,report=c['limblessProof'].get('reportImage'))
    out=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Native actor presentation</title><style>body{background:#142f27;color:#eee;font:16px system-ui;margin:24px;max-width:1500px}a{color:#ade3cc}.views{display:flex;flex-wrap:wrap;gap:12px}figure{margin:0}img{background:#142f27;max-width:100%;height:auto}figcaption{max-width:256px;padding:8px 0}section{border-top:1px solid #628779;margin-top:30px;padding-top:15px}p{max-width:900px}h1,h2,h3{font-weight:600}</style><h1>Native actor presentation</h1><p>Heads now overlap the source neck opening. Headgear shares the same translation. Body source images are unchanged. Derived head textures normalize ink at the same physical registration. Finished garment exports retain their outlines and restrained chest contour. Dromads retain their intrinsic long necks.</p><p>Each close-up is an actual isolated Unity scene camera capture of the runtime layers, separate from the full native map-camera screenshot below. Click an image for the original PNG. Independent visual review is recorded separately.</p>']
    out.append('<p>NPC scale is calibrated against native Qud sprites (62% of the previous actor size); the player is unchanged. These close-ups fit each actor to the inspection camera, so assess world scale in the full map images.</p><label>Surface colors: <select id="palette"><option value="report">White wool report default</option><option value="native">Actual NPC source palette</option></select></label><p>White wool is a separately captured report diagnostic. Skin, horns and equipment retain their current colors. Native map screenshots always retain the source palette.</p>')
    for race in ['human','dromad','sheeptaur']:
        out.append('<section><h2>'+race.title()+'</h2>')
        for sex in ['male','female']:
            variants=sorted((v for v in fixtures if v['family']==race and v['sex']==sex),key=lambda v:v['variant'])
            out.append('<h3>'+sex.title()+'</h3>')
            for v in variants:
                out.append('<p>'+html.escape(v['variant'])+'</p><div class="views">')
                for direction,label in [('S','Front'),('E','Side'),('N','Back'),('W','Mirrored side')]:
                    out.append(actor(by['limbless-variants-'+direction],v['id'],label))
                out.append('</div>')
        out.append('</section>')
    out.append('<section><h2>Native map camera</h2><p>Full native view; these images are not enlarged actor-camera proofs.</p>')
    for phase in ['limbless-equipped-rest','limbless-variants-S']:
        out.append(pic(by[phase]['replacement'],phase,1280))
    out.append('</section><script>document.querySelector("#palette").onchange=e=>{for(const im of document.querySelectorAll("img[data-native]")){im.src=im.dataset[e.target.value];im.parentElement.href=im.src;}};</script></html>');a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text('\n'.join(out),encoding='utf-8')
    print(a.output)
if __name__=='__main__':main()
