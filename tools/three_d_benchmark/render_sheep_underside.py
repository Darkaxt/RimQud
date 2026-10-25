"""Clarify haunch/foot continuity on the unchanged selected Sheeptaur geometry."""
from pathlib import Path
import hashlib
import json
import math
import argparse
import sys
import bpy

ARTIFACT=Path('D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/triposg/native-scheduler-sheep-v7/artifact')
EXPECTED='f38c949a26d2d163628f8b3a9bfe2a890b0809ff7f242c5231ae8f981cbdf222'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact',type=Path,default=ARTIFACT)
    parser.add_argument('--expected-sha',default=EXPECTED)
    parser.add_argument('--front',type=int,default=270)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    artifact=args.artifact
    actual=hashlib.file_digest((artifact/'mesh.glb').open('rb'),'sha256').hexdigest()
    assert actual==args.expected_sha
    assert Path(bpy.data.filepath).resolve()==(artifact/'inspection.blend').resolve()
    scene=bpy.context.scene;camera=scene.camera
    scene.render.threads_mode='FIXED';scene.render.threads=2
    out=artifact/'leg-audit';out.mkdir(exist_ok=True)
    paths=[]
    for name,azimuth,elevation in [('front-low',args.front,-25),('side-low',0,-25),
                                   ('rear-low',(args.front+180)%360,-25),('underside',0,-90)]:
        az=math.radians(azimuth);el=math.radians(elevation)
        camera.location=(4*math.cos(az)*math.cos(el),4*math.sin(az)*math.cos(el),4*math.sin(el))
        camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler()
        path=out/(name+'.png');scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True);paths.append(str(path))
    record={'mesh_sha256':actual,'geometry_unchanged':True,'source_scene':str(artifact/'inspection.blend'),
            'renders':paths,'purpose':'Distinguish haunches with lower feet from separate accessory legs; no anatomical conclusion inferred automatically'}
    (out/'proof.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))


main()
