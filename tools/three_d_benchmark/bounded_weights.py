"""Materialize pinned safetensors one parameter at a time into an empty model.

Avoid a full float32 random model plus a second full checkpoint allocation before
half conversion. Check keys/shapes and use official Accelerate assignment.
"""
import json
from pathlib import Path
import struct


def checkpoint_header(path):
    with Path(path).open('rb') as stream:
        length=struct.unpack('<Q',stream.read(8))[0]
        if not 0<length<100_000_000:raise ValueError('Invalid safetensors header')
        header=json.loads(stream.read(length))
    return {k:v for k,v in header.items() if k!='__metadata__'},8+length


def load_into_empty(model,path,device,dtype=None,prefix='',retained_buffers=()):
    import torch
    from accelerate.utils import set_module_tensor_to_device,find_tied_parameters,retie_parameters
    header,base=checkpoint_header(path)
    if prefix:header={name[len(prefix):]:entry for name,entry in header.items() if name.startswith(prefix)}
    expected=model.state_dict()
    buffers=dict(model.named_buffers())
    for name in retained_buffers:
        if name not in buffers or buffers[name].is_meta:
            raise ValueError(f'Retained derived buffer must already be materialized: {name}')
    tied=find_tied_parameters(model)
    aliases={name for group in tied if set(group)&set(header) for name in group}
    if set(header)-set(expected) or set(expected)-set(header)-aliases-set(retained_buffers):
        raise ValueError(f'Checkpoint keys differ: missing{set(expected)-set(header)}, extra{set(header)-set(expected)}')
    types={'F64':torch.float64,'F32':torch.float32,'F16':torch.float16,'BF16':torch.bfloat16,
           'F8_E4M3':torch.float8_e4m3fn,'C64':torch.complex64,'C128':torch.complex128,
           'I64':torch.int64,'I32':torch.int32,'I16':torch.int16,'I8':torch.int8,'U8':torch.uint8,'BOOL':torch.bool}
    largest=0
    with Path(path).open('rb') as stream:
        for name,entry in header.items():
            if tuple(entry['shape'])!=tuple(expected[name].shape):raise ValueError(f'Shape differs: {name}')
            start,end=entry['data_offsets']; size=end-start
            stream.seek(base+start)
            data=bytearray(stream.read(size))
            if len(data)!=size:raise ValueError(f'Truncated checkpoint: {name}')
            value=torch.frombuffer(data,dtype=types[entry['dtype']]).reshape(entry['shape'])
            target_dtype=(dtype if dtype is not None and value.is_floating_point() else expected[name].dtype)
            set_module_tensor_to_device(model,name,device,value=value,dtype=target_dtype)
            largest=max(largest,size)
            del value,data
    retie_parameters(model,tied)
    if any(t.is_meta for t in model.state_dict().values()):raise RuntimeError('Unmaterialized weights remain')
    # Nonpersistent floating buffers (e.g. Fourier frequencies) are absent from
    # state_dict/checkpoint. Match upstream model.to(device,dtype) for those too.
    if dtype is not None:model.to(device=device,dtype=dtype).eval()
    else:model.to(device).eval()
    return {'checkpoint':str(path),'prefix':prefix,'parameters_loaded':len(header),
            'tied_parameter_groups':len(tied),'retained_derived_buffers':list(retained_buffers),
            'largest_tensor_bytes':largest}
