"""Copy unchanged, hash-bound benchmark proof renders into the README gallery."""
import hashlib
import json
from pathlib import Path
import shutil
from PIL import Image

REPO=Path(__file__).resolve().parents[2]
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
DESTINATION=REPO/'docs/images/3d-benchmark'


def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    results=json.loads((EVIDENCE/'verified-results.json').read_text(encoding='utf-8'))
    attempts=json.loads((EVIDENCE/'manifest.json').read_text(encoding='utf-8'))['attempts']
    assert results['status']=='COMPLETE'
    pool=results['exports']+[r for r in results['uncapped_extension_exports'] if r['complete_candidate']]
    assets=[]
    DESTINATION.mkdir(parents=True,exist_ok=True)
    for candidate in ('triposg','reconviagen-v05'):
        for body in ('human','sheeptaur','dromad'):
            matches=[r for r in pool if r['candidate']==candidate and r['body']==body]
            assert len(matches)==1
            row=matches[0];artifact=Path(attempts[row['attempt']]['path'])/'artifact'
            assert sha(artifact/'mesh.glb')==row['mesh_sha256']
            proof=json.loads((artifact/'proof/proof.json').read_text(encoding='utf-8'))
            assert proof['geometry_only'] and proof['mesh_sha256']==row['mesh_sha256']
            views=['proof/azimuth-315.png']
            if candidate=='reconviagen-v05' and body=='sheeptaur':
                views+=['leg-audit/underside.png']
                extra=json.loads((artifact/'leg-audit/proof.json').read_text(encoding='utf-8'))
                assert extra['geometry_unchanged'] and extra['mesh_sha256']==row['mesh_sha256']
            for view in views:
                suffix='-underside' if view.startswith('leg-audit') else ''
                filename=f"{'triposg' if candidate=='triposg' else 'reconviagen'}-{body}{suffix}.png"
                source=artifact/view;target=DESTINATION/filename;digest=sha(source)
                with Image.open(source) as picture:
                    dimensions=list(picture.size);picture.verify()
                assert dimensions==[512,512]
                if target.exists():
                    assert sha(target)==digest,'Preserve changed published screenshot'
                else:shutil.copyfile(source,target)
                assert sha(target)==digest
                assert target.relative_to(REPO).as_posix() in (REPO/'README.md').read_text(encoding='utf-8')
                assets.append({'file':target.relative_to(REPO).as_posix(),'source_attempt':row['attempt'],
                    'source_view':view,'mesh_sha256':row['mesh_sha256'],'png_sha256':digest,
                    'dimensions':dimensions,'resource_profile':row['resource_profile'],'score':row['score'],
                    'raw_artifact_accepted':row['accepted']})
    (DESTINATION/'manifest.json').write_text(json.dumps({'geometry_only':True,
        'transformation':'Unchanged file copies; no crops, repainting or screenshot regeneration',
        'assets':assets},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'screenshots_verified':len(assets),'bytes':sum((REPO/a['file']).stat().st_size for a in assets),
                      'manifest':str(DESTINATION/'manifest.json')}))


if __name__=='__main__':main()
