"""CPU surface extraction without worst-case GPU triangle buffers."""
import numpy as np
from skimage.measure import marching_cubes


def surface_xyz(volume, level):
    # skimage returns coordinates in array-axis order; the TripoSR grid is xyz.
    vertices,faces,_,_=marching_cubes(np.asarray(volume,dtype=np.float32),level=level)
    return vertices,faces.astype(np.int64)


def triposr_mc(volume, level):
    import torch
    vertices,faces=surface_xyz(volume.detach().cpu().numpy(),level)
    # Match torchmcubes' zyx output convention; upstream helper reverses it.
    return torch.from_numpy(vertices[:,[2,1,0]].copy()),torch.from_numpy(faces)
