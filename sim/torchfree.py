"""Read PyTorch checkpoints without PyTorch (P1-2 fallback path).

Session 2 could not install PyTorch (download.pytorch.org is outside the
network allowlist; PyPI wheels pull GB of CUDA packages). This reads both
checkpoint formats (zip, torch >= 1.6, and the older legacy stream) into
NumPy arrays. The unpickler builds only whitelisted objects (OrderedDict,
tensor rebuilds, stub classes for nn.Module subclasses) and raises on
anything else, so a checkpoint cannot run code.

Verified 2026-11-28 to load: GG-CNN2 Cornell weights (state dict and full
model, 24 tensors, 66,676 values) and GR-ConvNet3 Cornell RGB-D and
Jacquard depth checkpoints (115 tensors, about 1.9M values each). The
forward pass is NOT implemented here.

    from sim.torchfree import load, params
    w = params(load(path))      # {"features.0.weight": ndarray, ...}
"""
import collections, pickle, sys, zipfile
import numpy as np

DT = {"FloatStorage": np.float32, "DoubleStorage": np.float64, "LongStorage": np.int64,
      "IntStorage": np.int32, "HalfStorage": np.float16, "BoolStorage": np.bool_, "ByteStorage": np.uint8}

class Stub:                       # stands in for any nn.Module class; keeps its __dict__
    def __init__(self, *a, **k): pass
    def __setstate__(self, st): self.__dict__.update(st if isinstance(st, dict) else {"_state": st})

def make_stub(name):
    return type(name, (Stub,), {})

def load_legacy(path):
    """Pre-1.6 torch.save format: magic, protocol, sys_info, object pickle, storage keys, raw storages."""
    import struct
    f = open(path, "rb")
    storages = {}
    def rebuild_tensor(storage, offset, size, stride, *rest):
        return ("lazy", storage, offset, tuple(size), tuple(stride))
    def rebuild_parameter(data, requires_grad, hooks, *rest):
        return data
    meta = {}
    class U(pickle.Unpickler):
        def find_class(self, mod, name):
            if (mod, name) == ("collections", "OrderedDict"): return collections.OrderedDict
            if (mod, name) == ("torch._utils", "_rebuild_tensor_v2"): return rebuild_tensor
            if (mod, name) == ("torch._utils", "_rebuild_parameter"): return rebuild_parameter
            if mod == "torch" and name.endswith("Storage"): return name
            if (mod, name) in (("builtins", "set"), ("__builtin__", "set")): return set
            if mod.startswith(("torch.nn", "inference.models", "models.")) or mod == "__main__":
                return make_stub(name)
            raise pickle.UnpicklingError(f"blocked {mod}.{name}")
        def persistent_load(self, pid):
            if pid[0] == "module":
                return pid[1]              # stub class from find_class
            _, stype, key, loc, numel, view = pid
            meta[key] = stype
            return key
    for _ in range(3):           # magic number, protocol version, sys info
        U(f).load()
    obj = U(f).load()
    keys = U(f).load()
    for k in keys:
        n = struct.unpack("<q", f.read(8))[0]
        dt = np.dtype(DT[meta[k]])
        storages[k] = np.frombuffer(f.read(n * dt.itemsize), dtype=dt)
    def resolve(x):
        if isinstance(x, tuple) and len(x) == 5 and x[0] == "lazy":
            _, key, off, size, stride = x
            arr = storages[key]
            if len(size) == 0:
                return arr[off]
            return np.lib.stride_tricks.as_strided(arr[off:], shape=size, strides=[s * arr.itemsize for s in stride]).copy()
        if isinstance(x, dict):
            for k in list(x): x[k] = resolve(x[k])
            return x
        if isinstance(x, Stub):
            resolve(x.__dict__); return x
        return x
    return resolve(obj)

def load(path):
    if not zipfile.is_zipfile(path):
        return load_legacy(path)
    zf = zipfile.ZipFile(path)
    root = zf.namelist()[0].split("/")[0]
    def rebuild_tensor(storage, offset, size, stride, *rest):
        arr = storage
        n = int(np.prod(size)) if len(size) else 1
        if len(size) == 0:
            return arr[offset]
        return np.lib.stride_tricks.as_strided(arr[offset:], shape=size,
                                               strides=[s * arr.itemsize for s in stride]).copy()
    def rebuild_parameter(data, requires_grad, hooks, *rest):
        return data
    class U(pickle.Unpickler):
        def find_class(self, mod, name):
            if (mod, name) == ("collections", "OrderedDict"): return collections.OrderedDict
            if (mod, name) == ("torch._utils", "_rebuild_tensor_v2"): return rebuild_tensor
            if (mod, name) == ("torch._utils", "_rebuild_parameter"): return rebuild_parameter
            if mod == "torch" and name.endswith("Storage"): return name
            if (mod, name) == ("builtins", "set") or (mod, name) == ("__builtin__", "set"): return set
            if mod.startswith(("torch.nn", "inference.models", "models.")) or mod == "__main__":
                return make_stub(name)
            raise pickle.UnpicklingError(f"blocked {mod}.{name}")
        def persistent_load(self, pid):
            _, stype, key, loc, numel = pid
            raw = zf.read(f"{root}/data/{key}")
            return np.frombuffer(raw, dtype=DT[stype])
    return U(zf.open(f"{root}/data.pkl")).load()

def params(obj, prefix=""):
    """Flatten a stubbed module tree (or a state dict) into name -> array."""
    out = {}
    if isinstance(obj, dict) and all(isinstance(v, np.ndarray) for v in obj.values()):
        return dict(obj)
    d = obj.__dict__
    for k, v in (d.get("_parameters") or {}).items():
        if v is not None: out[prefix + k] = v
    for k, v in (d.get("_buffers") or {}).items():
        if v is not None: out[prefix + k] = v
    for k, m in (d.get("_modules") or {}).items():
        out.update(params(m, prefix + k + "."))
    return out

if __name__ == "__main__":   # python -I -m sim.torchfree <checkpoint> ...
    for p in sys.argv[1:]:
        obj = load(p)
        ps = params(obj)
        print(p.split("/")[-2] + "/" + p.split("/")[-1], type(obj).__name__, len(ps), "tensors,",
              sum(v.size for v in ps.values()), "values; e.g.", list(ps.items())[0][0], list(ps.items())[0][1].shape)
