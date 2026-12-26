"""Phase 8: GR-ConvNet and GG-CNN2 energy per inference on Jetson AGX Orin from the Pagoda energy roofline
(arXiv:2509.20189 v1, PREPRINT). CALCULATED from a preprint model; reported beside the frozen ASSUMED values, which are
not replaced.

Pagoda Eq. (1): T = max(W / FLOPs_peak, Q / BW_peak). Eq. (2): E = eps_flop W + eps_mop Q + pi0 T.
Parameters printed for the 32 GB AGX Orin dev kit at MAXN, FP32/TF32 (Sec. 5.2.4, 7.3.1): eps_flop 3.86 pJ/FLOP,
eps_mop 141.38 pJ/B, pi0 17.9 W, peak 14.7 TFLOP/s, BW 164.4 GB/s. No parameters are printed for the 30 W mode, the
64 GB module or FP16, so these are applied as printed (a limit).
W and Q per layer follow Pagoda Sec. 6.1: conv W = N Cout Hout Wout (2 Cin K K + 1), Q = D (N Cin Hin Win + Cout Cin K K
+ Cout + N Cout Hout Wout), D = 4 bytes (FP32); other layers: input read + parameters + output write, with the FLOP
counts noted in layer_counts(). Architectures from sim/grasp_nets.py (no weights needed); inputs as in the frozen
experiment: GR-ConvNet 1x1x224x224 depth (Jacquard-depth checkpoint, 32 channels), GG-CNN2 1x1x300x300.
"""
from __future__ import annotations

import json
import os

import torch
import torch.nn as nn
import torch.nn.functional as F

from sim.grasp_nets import GGCNN2, GenerativeResnet, ResidualBlock

EPS_FLOP, EPS_MOP, PI0, PEAK, BW, D = 3.86e-12, 141.38e-12, 17.9, 14.7e12, 164.4e9, 4


def layer_counts(net, x):
    tot = {"W": 0.0, "Q": 0.0}
    rows = []

    def add(name, W, Q):
        tot["W"] += W
        tot["Q"] += Q
        rows.append((name, W, Q))

    def hook(mod, inp, out):
        i = inp[0]
        o = out
        if isinstance(mod, nn.Conv2d):
            N, Ci, Hi, Wi = i.shape
            _, Co, Ho, Wo = o.shape
            kk = mod.kernel_size[0] * mod.kernel_size[1]
            W = N * Co * Ho * Wo * (2 * Ci * kk // mod.groups + 1)
            Q = D * (i.numel() + Co * Ci * kk // mod.groups + Co + o.numel())
            add(f"conv {tuple(i.shape)}->{tuple(o.shape)}", W, Q)
        elif isinstance(mod, nn.ConvTranspose2d):
            N, Ci, Hi, Wi = i.shape
            Co = o.shape[1]
            kk = mod.kernel_size[0] * mod.kernel_size[1]
            W = 2 * N * Ci * Hi * Wi * Co * kk + o.numel()          # each input pixel scattered, plus bias
            Q = D * (i.numel() + Ci * Co * kk + Co + o.numel())
            add(f"convT {tuple(i.shape)}->{tuple(o.shape)}", W, Q)
        elif isinstance(mod, nn.BatchNorm2d):
            add("bn", 2 * o.numel(), D * (i.numel() + o.numel() + 4 * o.shape[1]))   # scale and shift
        elif isinstance(mod, nn.ReLU):
            add("relu", o.numel(), D * (i.numel() + o.numel()))
        elif isinstance(mod, nn.MaxPool2d):
            add("maxpool", o.numel() * mod.kernel_size ** 2, D * (i.numel() + o.numel()))
        elif isinstance(mod, nn.UpsamplingBilinear2d):
            add("upsample", 8 * o.numel(), D * (i.numel() + o.numel()))              # 4 taps, multiply-add
        elif isinstance(mod, ResidualBlock):
            add("residual add", o.numel(), D * 3 * o.numel())

    hs = [m.register_forward_hook(hook) for m in net.modules()
          if isinstance(m, (nn.Conv2d, nn.ConvTranspose2d, nn.BatchNorm2d, nn.ReLU, nn.MaxPool2d,
                            nn.UpsamplingBilinear2d, ResidualBlock))]
    orig = F.relu

    def relu(t, inplace=False):
        add("relu (functional)", t.numel(), D * 2 * t.numel())
        return orig(t, inplace=inplace)
    F.relu = relu
    try:
        with torch.no_grad():
            net.eval()(x)
    finally:
        F.relu = orig
        for h in hs:
            h.remove()
    return tot, rows


def energy(W, Q):
    T = max(W / PEAK, Q / BW)
    return {"W_GFLOP": W / 1e9, "Q_MB": Q / 1e6, "intensity_flop_per_byte": W / Q, "T_roofline_ms": 1e3 * T,
            "bound": "compute" if W / PEAK >= Q / BW else "memory",
            "E_flop_J": EPS_FLOP * W, "E_mop_J": EPS_MOP * Q, "E_dynamic_J": EPS_FLOP * W + EPS_MOP * Q,
            "E_static_at_T_roofline_J": PI0 * T, "E_total_at_T_roofline_J": EPS_FLOP * W + EPS_MOP * Q + PI0 * T}


def main():
    torch.set_num_threads(1)
    out = {"note": __doc__.splitlines()[0], "params": {"eps_flop_pJ": 3.86, "eps_mop_pJ_per_B": 141.38, "pi0_W": 17.9,
           "peak_TFLOPs": 14.7, "BW_GBs": 164.4, "mode": "AGX Orin 32GB dev kit, MAXN, FP32/TF32 (Pagoda)"}}
    for name, net, shape in (("GR-ConvNet (Jacquard-d, 32 ch)", GenerativeResnet(input_channels=1, channel_size=32), (1, 1, 224, 224)),
                             ("GG-CNN2", GGCNN2(), (1, 1, 300, 300))):
        tot, rows = layer_counts(net, torch.zeros(shape))
        out[name] = energy(tot["W"], tot["Q"]) | {"layers": len(rows), "input": list(shape)}
    out["frozen_assumed"] = {"GR-ConvNet light": {"J": 23.0 * 0.05, "basis": "23 W x 50 ms [A]"},
                             "GR-ConvNet industrial": {"J": 9.31 * 0.10, "basis": "9.31 W x 100 ms [A]"},
                             "GG-CNN2 light": {"J": 20.0 * 0.03, "basis": "20 W CPU x 30 ms [A]"}}
    os.makedirs("results/phase8", exist_ok=True)
    json.dump(out, open("results/phase8/pagoda_estimate.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "note"}, indent=1))


if __name__ == "__main__":
    main()
