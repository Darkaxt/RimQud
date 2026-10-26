"""Same native FP32 LayerNorm per independent row with bounded temporary storage."""
def bounded_forward(self,x,chunk_rows=8192):
    import torch
    shape=tuple(self.normalized_shape)
    rows=x.reshape((-1,)+shape)
    output=torch.empty(x.shape,dtype=x.dtype,device=x.device)
    flat=output.reshape(rows.shape)
    for start in range(0,len(rows),chunk_rows):
        flat[start:start+chunk_rows]=torch.nn.functional.layer_norm(
            rows[start:start+chunk_rows].float(),shape,self.weight,self.bias,self.eps).to(x.dtype)
    return output

def audit_and_install():
    import gc
    import torch
    from sparc3d.nn.norm import LayerNorm32
    original=LayerNorm32.forward;checks=[]
    with torch.inference_mode():
        for dtype in (torch.float16,torch.bfloat16,torch.float32):
            module=LayerNorm32(2112).cuda().requires_grad_(False)
            module.weight.uniform_(.5,1.5);module.bias.uniform_(-.1,.1)
            values=torch.randn(16401,2112,device='cuda',dtype=dtype)
            expected=original(module,values);actual=bounded_forward(module,values)
            exact=torch.equal(expected,actual)
            checks.append({'dtype':str(dtype),'rows':16401,'channels':2112,'bit_exact':exact,
                'max_abs_error':float((expected-actual).abs().max())})
            assert exact,checks[-1]
            del module,values,expected,actual
    gc.collect();torch.cuda.empty_cache()
    LayerNorm32.forward=bounded_forward
    return {'chunk_rows':8192,'checks':checks,'scope':'Row batching only; same torch FP32 layer_norm, gains, biases, epsilon and output dtype'}
