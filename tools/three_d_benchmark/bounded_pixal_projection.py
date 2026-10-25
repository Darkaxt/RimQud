"""Select native Pixal3D sparse projection points before pointwise projection.

The native builder computes every dense point and indexes it afterwards. This
changes only that order, retaining native projections, feature extraction,
three-view averaging, NAF resolution and sparse feature layout.
"""


def sparse_condition(pipe,extractor,views,coords,camera):
    import torch
    from pixal3d.modules.sparse import SparseTensor
    assert coords.ndim==2 and coords.shape[1]==4 and torch.all(coords[:,0]==0)
    resolution=extractor.grid_resolution
    assert torch.all((coords[:,1:]>=0)&(coords[:,1:]<resolution))
    linear=coords[:,1].long()*resolution**2+coords[:,2].long()*resolution+coords[:,3].long()
    extractor.to(pipe.device)
    extractor.proj_grid.grid_points=extractor.proj_grid.grid_points[linear]
    global_features,projected=pipe._run_extractor(extractor,views,**camera)
    assert projected.shape[:2]==(1,len(coords))
    sparse=SparseTensor(feats=projected[0],coords=coords)
    return {'cond':{'global':global_features,'proj':sparse},
            'neg_cond':{'global':torch.zeros_like(global_features),
                        'proj':SparseTensor(feats=torch.zeros_like(projected[0]),coords=coords)}}


def audit_projection_selection():
    import torch
    from pixal3d.trainers.flow_matching.mixins.image_conditioned_proj import ProjGridMV
    grid=ProjGridMV(grid_resolution=8,image_resolution=512).cuda()
    original=grid.grid_points.clone()
    selected=torch.tensor([0,3,31,62,179,256,327,510,511],device='cuda')
    features=torch.linspace(-1,1,32*32*16,device='cuda').reshape(1,32,32,16)
    angle=torch.tensor([.8575560450553894],device='cuda')
    distance=torch.tensor([2.],device='cuda');scale=torch.tensor([1.],device='cuda')
    dense_views=[];sparse_views=[]
    for index in range(3):
        matrix=grid.front_view_transform_matrix.clone().unsqueeze(0)
        matrix[:,1,3]=-2.;matrix[:,0,3]=index*.25
        grid.grid_points=original
        dense=grid(features+index,angle,distance,scale,matrix)
        grid.grid_points=original[selected]
        sparse=grid(features+index,angle,distance,scale,matrix)
        assert torch.equal(dense[:,selected],sparse),'Native pointwise projection differs'
        dense_views.append(dense[:,selected].contiguous())
        sparse_views.append(sparse.contiguous())
    for index in (1,2):
        dense_views[0].add_(dense_views[index]);sparse_views[0].add_(sparse_views[index])
    assert torch.equal(dense_views[0].div_(3),sparse_views[0].div_(3))
    return {'native_ProjGridMV_used':True,'device':'cuda','dense_grid_resolution':8,
            'selected_point_count':len(selected),'three_view_projection_and_average_bit_exact':True,
            'scope':'Pointwise native projection/index reordering, not complete model fidelity'}
