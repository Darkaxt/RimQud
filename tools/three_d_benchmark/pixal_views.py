"""Bind the three drawings to explicit estimated Pixal3D cameras.

Drawings have no measured intrinsics. Preserve their common canvas alignment:
one identical crop/padding transform for every view, no per-view stretching or
independent recentering, and native default perspective as an approximation.
"""
import hashlib
import json
import math
from pathlib import Path
from PIL import Image


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def prepare(bindings,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    images={};boxes=[]
    for item in bindings:
        assert sha(item['path'])==item['sha256'],'Bound drawing changed'
        image=Image.open(item['path']).convert('RGBA')
        box=image.getchannel('A').point(lambda value:255 if value>204 else 0).getbbox()
        assert box,'Empty drawing alpha'
        images[item['view']]=image;boxes.append(box)
    assert len({im.size for im in images.values()})==1,'Common authoring canvas required'
    left=min(b[0] for b in boxes);top=min(b[1] for b in boxes)
    right=max(b[2] for b in boxes);bottom=max(b[3] for b in boxes)
    distance=2.0;fov=0.8575560450553894
    # A unit reference box at the canonical distance occupies this fraction
    # of the image. Padding preserves the native camera's framing convention.
    occupancy=1/(2*distance*math.tan(fov/2))
    size=math.ceil(max(right-left,bottom-top)/occupancy)
    x=round((left+right-size)/2);y=round((top+bottom-size)/2)
    crop=(x,y,x+size,y+size)
    poses={
        'south':[[1,0,0,0],[0,0,-1,-distance],[0,1,0,0],[0,0,0,1]],
        # Camera at -X: canonical forward -Y projects toward image-right.
        'east':[[0,0,-1,-distance],[-1,0,0,0],[0,1,0,0],[0,0,0,1]],
        'north':[[-1,0,0,0],[0,0,1,distance],[0,1,0,0],[0,0,0,1]],
    }
    frames=[]
    for view in ('south','east','north'):
        path=out/f'body-{view}.png';images[view].crop(crop).save(path)
        frames.append({'view':view,'file_path':path.name,'sha256':sha(path),
                       'transform_matrix':poses[view],'camera_angle_x':fov})
    record={'mesh_scale':1.0,'camera_angle_x':fov,'frames':frames,
            'calibration_status':'Estimated orthogonal camera directions and native perspective intrinsics, not measured cameras; source drawings are stylized near-orthographic',
            'common_crop_xyxy':crop,'pixel_transform':'Identical integer crop/padding on all three original canvases; no independent recentering, stretching or repainting',
            'nominal_unit_extent_image_fraction':occupancy,'source_bindings':bindings}
    (out/'transforms.json').write_text(json.dumps(record,indent=2))
    return record


def audit_projection():
    """Check actual native camera projection on analytic directional markers."""
    import torch
    from pixal3d.trainers.flow_matching.mixins.image_conditioned_proj import project_points_to_image_batch
    distance=2.;fov=torch.tensor([0.8575560450553894])
    front=torch.tensor([[[1,0,0,0],[0,0,-1,-distance],[0,1,0,0],[0,0,0,1]]],dtype=torch.float32)
    east=torch.tensor([[[0,0,-1,-distance],[-1,0,0,0],[0,1,0,0],[0,0,0,1]]],dtype=torch.float32)
    # Origin, above, forward, world-right in the source world (Z-up).
    points=torch.tensor([[0,0,0],[0,0,.5],[0,-.5,0],[.5,0,0]],dtype=torch.float32)
    south_pixels,_,_=project_points_to_image_batch(points,front,fov,resolution=512)
    east_pixels,_,_=project_points_to_image_batch(points,east,fov,resolution=512)
    assert torch.allclose(south_pixels[0,0],torch.tensor([256.,256.]))
    assert torch.allclose(east_pixels[0,0],torch.tensor([256.,256.]))
    assert south_pixels[0,1,1]<256 and east_pixels[0,1,1]<256,'World-up must project upward'
    assert south_pixels[0,3,0]>256,'Front screen-right orientation'
    assert east_pixels[0,2,0]>256,'Forward must face image-right in the east view'
    return {'native_projection_direction_checks_passed':True,'estimated_calibration_only':True,
            'south_pixels':south_pixels.tolist(),'east_pixels':east_pixels.tolist()}
