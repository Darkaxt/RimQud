"""Read-only projection analysis and HTML inspection sheet for the mesh trial."""
from pathlib import Path
import json,hashlib,html
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'local/limbless-pilot-v1/equipment/detailed-body-fit-trial-v4'

def main():
    rows=json.loads((OUT/'receipt.json').read_text());results=[];sections=[]
    for row in rows:
        key=row['variant'];parts=[];metrics={}
        for face in ['south','east','north']:
            original=ROOT/row['source_body'][face]['path'];candidate=ROOT/row['views'][face]['path']
            assert hashlib.sha256(original.read_bytes()).hexdigest()==row['source_body'][face]['sha256']
            a=np.array(Image.open(original).convert('RGBA'))[:,:,3]>127
            b=np.array(Image.open(candidate).convert('RGBA'))[:,:,3]>127
            assert a.shape==b.shape
            metrics[face]={'silhouette_iou':float((a&b).sum()/(a|b).sum()),'source_preserved':True}
            # Report is equipment/<trial>/index.html, two levels below pilot.
            source_url='../../'+row['source_body'][face]['path'].split('local/limbless-pilot-v1/')[1]
            parts.append(f'<figure><figcaption>{face.title()} · source / mesh</figcaption><div class="pair"><img alt="{key} {face} original" src="{source_url}"><img alt="{key} {face} fitting mesh" src="{key}/body-{face}.png"></div><small>Silhouette overlap {metrics[face]["silhouette_iou"]:.1%}</small></figure>')
        results.append({'variant':key,'views':metrics,'geometry':row['geometry']})
        sections.append(f'<section><h2>{html.escape(key.replace("-"," ").title())}</h2><p><a href="{key}/detailed-fitting-body.blend">Editable Blender scene</a> · <a href="{key}/detailed-fitting-body.glb">3D mesh (GLB)</a> · <a href="{key}/receipt.json">Source and geometry checks</a></p><div class="views">'+''.join(parts)+f'</div><figure><figcaption>Oblique geometry inspection</figcaption><img class="oblique" alt="{key} oblique mesh" src="{key}/body-oblique.png"></figure></section>')
    (OUT/'projection-verification.json').write_text(json.dumps(results,indent=2)+'\n')
    document='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Detailed fitting body trial</title><style>body{margin:0 auto;max-width:1500px;padding:24px;font:16px/1.5 system-ui;background:#102820;color:#ecf1ed}a{color:#a8dded}h1,h2{line-height:1.2}section{border-top:1px solid #688278;margin-top:28px;padding-top:12px}.views{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}figure{margin:0;text-align:center}figcaption{text-align:left;color:#d2dfd8}.pair{display:flex}.pair img{width:50%;height:auto;object-fit:contain}.oblique{width:min(600px,100%)}small{color:#cedbd4}.status{border-left:4px solid #dcb273;padding:12px;background:#26382d}@media(max-width:750px){.views{grid-template-columns:1fr}body{padding:14px}}</style><h1>Detailed fitting body trial</h1><p>Two source-bound Dromad test meshes. Original body images are unchanged; heads stay separate.</p><p class="status">Experimental candidates. Clean topology and export checks do not prove anatomical quality or clothing fit. Independent review is recorded separately. No production asset has been replaced.</p><p>The earlier embossed-line approach was rejected. These meshes use smooth silhouette sections and restrained authored anatomical volumes. Hidden depth remains an artistic estimate. Robe drape and material corrections remain open.</p>'''+''.join(sections)+'</html>'
    review=ROOT/'evidence/limbless-pilot-v1/volumetric-fitting-mesh-review-v4-20261024.json'
    if review.exists():
        document=document.replace('Independent review is recorded separately.', 'Independent review: both need changes. Female chest notch; male neck ledge and ring-like folds; both humps too pointed. These are diagnostic meshes, not approved detailed fitting bodies.')
    (OUT/'index.html').write_text(document,encoding='utf-8')
    print(json.dumps(results))

if __name__=='__main__':main()
