"""Build the local rotatable anatomy inspection report and source comparisons."""
from pathlib import Path
import json,hashlib,shutil
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'local/limbless-pilot-v1/equipment/anatomical-body-trial-v2'

def main():
    rows=json.loads((OUT/'receipt.json').read_text());sections=[];checks=[]
    for row in rows:
        key=row['variant'];label=key.replace('-',' ').title();pairs=[];metrics={}
        for face in ['south','east','north']:
            info=row['source_body'][face];src=ROOT/info['path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==info['sha256'];mesh=ROOT/row['views'][face]['path']
            a=np.array(Image.open(src).convert('RGBA'))[:,:,3]>127;b=np.array(Image.open(mesh).convert('RGBA'))[:,:,3]>127
            metrics[face]={'silhouette_iou':float((a&b).sum()/(a|b).sum()),'source_preserved':True}
            url='../../'+info['path'].split('local/limbless-pilot-v1/')[1]
            pairs.append(f'<figure><figcaption>{face.title()} · source / sculpt</figcaption><div class="pair"><img alt="Original {label} {face}" src="{url}"><img alt="Sculpt {label} {face}" src="{key}/body-{face}.png"></div></figure>')
        checks.append({'variant':key,'views':metrics,'geometry':row['geometry']})
        sections.append(f'<section data-variant="{key}" hidden><h2>{label}</h2><p><a href="{key}/anatomical-body.blend">Editable anatomy and sculpt</a> · <a href="{key}/anatomical-body.glb">Download GLB</a> · <a href="{key}/controls.json">Anatomical controls</a></p><div class="views">'+''.join(pairs)+f'</div><details><summary>Eight-angle turntable</summary><div class="turntable">'+''.join(f'<figure><img loading="lazy" alt="{label} {i*45} degrees" src="{key}/body-{ {0:"south",2:"east",4:"north",6:"west"}.get(i,f"angle-{i*45:03d}")}.png"><figcaption>{i*45}°</figcaption></figure>' for i in range(8))+'</div></details></section>')
    (OUT/'projection-verification.json').write_text(json.dumps(checks,indent=2)+'\n')
    options=''.join(f'<option value="{r["variant"]}">{r["variant"].replace("-"," ").title()}</option>' for r in rows)
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Anatomical Dromad sculpt</title><style>body{max-width:1400px;margin:0 auto;padding:24px;font:16px/1.5 system-ui;background:#102820;color:#ecf1ed}h1,h2{line-height:1.2}a{color:#a8dded}button,select{font:inherit;color:inherit;background:#233d33;border:1px solid #80988d;border-radius:5px;padding:8px 12px}button{cursor:pointer}button:focus-visible,select:focus-visible,canvas:focus-visible{outline:3px solid #e4bd83;outline-offset:3px}.toolbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center}canvas{width:100%;height:620px;display:block;touch-action:none;cursor:grab;border:1px solid #597366;border-radius:8px;margin-top:12px;box-sizing:border-box}.views{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.pair{display:flex}.pair img{width:50%;height:auto}.turntable{display:grid;grid-template-columns:repeat(4,1fr)}.turntable img{width:100%}figure{margin:0}figcaption{color:#cadbd2}section{margin-top:28px;border-top:1px solid #597366;padding-top:12px}.notice{border-left:4px solid #e4bd83;padding-left:12px}#viewer-status{min-height:24px;color:#d4dfd9}details{margin-top:20px}@media(max-width:750px){body{padding:14px}canvas{height:440px}.views{grid-template-columns:1fr}.turntable{grid-template-columns:repeat(2,1fr)}}</style><h1>Anatomical Dromad sculpt</h1><p>One physical body, freely rotatable. Pectorals, belly, lateral fat, neck bulge and rounded hump are modeled as anatomical volumes. The neutral clay contains no projected source drawing.</p><p class="notice">Revised anatomy study · visual review pending. Hidden depth is authored. Original 2D bodies remain unchanged; these meshes have not replaced clothing or game assets.</p><div class="toolbar"><label for="body">Body</label><select id="body">'''+options+'''</select><button data-angle="0">Front</button><button data-angle="45">45°</button><button data-angle="90">Side</button><button data-angle="180">Back</button><button id="zoom-in" aria-label="Zoom in">+</button><button id="zoom-out" aria-label="Zoom out">−</button></div><canvas id="sculpt" tabindex="0" aria-label="Rotatable 3D anatomical sculpt. Drag or use arrow keys to rotate."></canvas><p id="viewer-status" role="status">Loading sculpt…</p>'''+''.join(sections)+'<script src="anatomical-viewer.js"></script></html>'
    review=ROOT/'evidence/limbless-pilot-v1/anatomical-sculpt-review-v2-20261024.json'
    if review.exists():
        html=html.replace('Revised anatomy study · visual review pending.', 'Independently approved for anatomical study and rotation. Side proportions remain approximate; final source fidelity and clothing fit are unapproved.')
        html=html.replace('Original 2D bodies remain unchanged;', 'Garments will use separate meshes with adjustable ease, tension and drape. Original 2D bodies remain unchanged;')
    (OUT/'index.html').write_text(html,encoding='utf-8');shutil.copyfile(ROOT/'tools/report_assets/anatomical-viewer.js',OUT/'anatomical-viewer.js')
    print(json.dumps(checks))

if __name__=='__main__':main()
