"""read a pre-1.6 torch checkpoint without running anything in it: only the three names a weight file needs are allowed"""
import pickle,struct,collections,torch,torch._utils
class U(pickle.Unpickler):
    ok={('torch._utils','_rebuild_tensor_v2'):None,('torch','FloatStorage'):'f',('torch','ByteStorage'):'b',('collections','OrderedDict'):collections.OrderedDict}
    def find_class(s,m,n):
        if (m,n) not in s.ok: raise pickle.UnpicklingError(f'refused {m}.{n}')
        if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a:(st,off,size,stride)
        return s.ok[(m,n)] if n=='OrderedDict' else n
    def persistent_load(s,p): return (p[1],p[2])   # type, key
def load(f):
    h=open(f,'rb'); [U(h).load() for _ in range(3)]; d=U(h).load(); keys=U(h).load(); st={}
    kinds={v[0][1]:v[0][0] for v in d.values()}
    for k in keys:
        n=struct.unpack('<q',h.read(8))[0]; w,t=(4,torch.float32) if kinds[k]=='FloatStorage' else (1,torch.uint8)
        st[k]=torch.frombuffer(bytearray(h.read(n*w)),dtype=t)
    return {k:st[v[0][1]].as_strided(v[2],v[3],v[1]).clone() for k,v in d.items()}
