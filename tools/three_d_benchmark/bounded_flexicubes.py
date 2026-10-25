"""Same pointwise FlexiCubes normalization, only for the selected surface cubes.

The native method normalizes all res**3 rows and then gathers surf_cubes. Gathering
first commutes with these pointwise functions and avoids full-grid temporaries.
The full scalar field, cube topology, resolution and downstream mesher stay native.
"""


def normalize_surface_weights(self,beta,alpha,gamma_f,surf_cubes,weight_scale):
    import torch
    count=int(surf_cubes.sum().item())
    beta=(torch.tanh(beta[surf_cubes])*weight_scale+1) if beta is not None else torch.ones((count,12),dtype=torch.float,device=self.device)
    alpha=(torch.tanh(alpha[surf_cubes])*weight_scale+1) if alpha is not None else torch.ones((count,8),dtype=torch.float,device=self.device)
    gamma_f=(torch.sigmoid(gamma_f[surf_cubes])*weight_scale+(1-weight_scale)/2) if gamma_f is not None else torch.ones(count,dtype=torch.float,device=self.device)
    return beta,alpha,gamma_f
