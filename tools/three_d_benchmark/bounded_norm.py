"""Equivalent FP32 group normalization without full-feature FP32 temporaries.

Hi3DGen's SparseGroupNorm32 expands the entire feature array to FP32, creates a
second zeros array, then group_norm materializes a transposed dense copy. Process
one complete normalization group at a time: same population, epsilon and affine
parameters, with only reduction roundoff differing from the fused kernel.
"""


def group_norm32(feats,layout,groups,eps,weight=None,bias=None):
    import torch
    channels=feats.shape[1]
    if channels%groups:raise ValueError('Channels must divide into complete groups')
    width=channels//groups
    result=torch.empty_like(feats)
    for span in layout:
        for start in range(0,channels,width):
            stop=start+width
            group=feats[span,start:stop].to(torch.float32,copy=True).contiguous()
            variance,mean=torch.var_mean(group,correction=0)
            group.sub_(mean).mul_(torch.rsqrt(variance+eps))
            if weight is not None:group.mul_(weight[start:stop].float())
            if bias is not None:group.add_(bias[start:stop].float())
            result[span,start:stop]=group.to(feats.dtype)
    return result


def sparse_forward(self,input):
    return input.replace(group_norm32(input.feats,input.layout,self.num_groups,
                                     self.eps,self.weight,self.bias))
