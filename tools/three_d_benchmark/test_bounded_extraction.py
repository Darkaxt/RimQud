"""Asymmetric analytic surface verifies upstream axis/scale registration."""
import numpy as np
from bounded_extraction import surface_xyz


def main():
    n=96
    grid=np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij'),axis=-1)
    center=np.array([31.,45.,55.]); radii=np.array([13.,21.,29.])
    field=1-np.sum(((grid-center)/radii)**2,axis=-1)
    vertices,faces=surface_xyz(field,0)
    actual_center=(vertices.min(0)+vertices.max(0))/2
    actual_radii=(vertices.max(0)-vertices.min(0))/2
    np.testing.assert_allclose(actual_center,center,atol=.05)
    np.testing.assert_allclose(actual_radii,radii,atol=.05)
    assert np.isfinite(vertices).all() and len(faces)>0
    print({'axis_and_bounds_verified':True,'vertices':len(vertices),'faces':len(faces)})


if __name__=='__main__':main()
