# Phase 8: open power sources (owner request, 2026-12-26)

Branch `phase8-open-sources`, created from `phase8-offload-regime` at `7b4af45`.

- NVIDIA's Jetson PowerEstimator was skipped at the owner's request: it redirects to login.nvidia.com.
- **No frozen parameter is changed.** Everything below is reported beside the frozen values or used as reference
  marks.
- **Sleep power and wake time have no open source.** They stay [A] (forum posts) and are swept.

## 1. MLPerf Inference Edge, NVIDIA closed division, Jetson AGX Orin 64G dev kit
**Status: SOURCED (MLPerf, measured).**
- Power is the PTDaemon "Watts,avg,min,max,samples,errors,valid" line in the MaxQ runs' `performance/power/server.json`.
- It is **wall AC power of the whole dev kit** (Yokogawa WT330-series analyser; MLCommons rules), not the module
  alone.
- **Result IDs** were not found in the GitHub repositories; the MLCommons results page is dynamic.
- **Power mode:** no system JSON states nvpmodel or clocks. "MaxQ" is NVIDIA's power-optimised submission, and the
  v3.1 MaxQ system lists a 65 W USB-C supply with the Wi-Fi module removed.
- v3.0 rows were not checked directly, so they are not used.

**Verified 2026-12-26 by direct download** (v3.1, `.../results/Orin_TRT_MaxQ/<benchmark>/SingleStream/`):

| Benchmark | Mean latency | p90 latency | Avg power, testing phase | Energy per inference [C] |
|---|---|---|---|---|
| ResNet-50 (image classification) | 1.421 ms | 1.636 ms | **13.53 W** | 13.531 W × 1.4215 ms = **19.2 mJ** |
| RetinaNet (object detection, 800×800) | 20.53 ms | 21.17 ms | **23.01 W** | 23.009 W × 20.531 ms = **0.472 J** |

- **Energy per inference is CALCULATED:** measured average power × measured mean latency. In SingleStream, queries
  run one at a time.
- It is whole-system energy, idle included, so it **overstates the on-robot increment.**

Raw files:
- https://raw.githubusercontent.com/mlcommons/inference_results_v3.1/main/closed/NVIDIA/results/Orin_TRT_MaxQ/resnet50/SingleStream/performance/power/server.json
- https://raw.githubusercontent.com/mlcommons/inference_results_v3.1/main/closed/NVIDIA/results/Orin_TRT_MaxQ/resnet50/SingleStream/performance/run_1/mlperf_log_summary.txt
- The same two paths with `retinanet` in place of `resnet50`.

**Latency only, no power submission** (Orin_TRT; p90 as read by a fetch agent, not re-downloaded):

| Round | Benchmark | p90 latency |
|---|---|---|
| v3.1 | BERT-99 | 5.70 ms |
| v3.1 | 3D-UNet-99 | 3,800 ms |
| v3.1 | RNN-T | 93.0 ms |
| v4.1 | GPT-J-99 (6B LLM) | 4,150 ms |
| v4.1 | Stable Diffusion XL | 9,964 ms |

- **Energy is not reported for these, so they are not placed on the energy axis.**
- MLPerf models are **reference marks, not deciding workloads** (owner's clarification, part1 §13).

## 2. Pagoda energy roofline
Prashanthi S. K. et al., "Pagoda: An Energy and Time Roofline Study for DNN Workloads on Edge Accelerators",
arXiv:2509.20189 v1. **Status: PREPRINT.**

**The model:**
- E = ε_flop·W + ε_mop·Q + π0·T (Eq. 2), with T = max(W ÷ peak FLOP/s, Q ÷ bandwidth) (Eq. 1).
- Printed parameters cover only the **32 GB AGX Orin dev kit at MAXN, FP32/TF32**: ε_flop 3.86 pJ/FLOP,
  ε_mop 141.38 pJ/B, π0 17.9 W, peak 14.7 TFLOP/s, bandwidth 164.4 GB/s.
- No parameters are printed for the 30 W mode the light robot assumes, for the 64 GB module, or for FP16.
- The paper reports **no validation of energy against measurement**.
- W and Q are analytical counts (no caches modelled).

**Applied here:** `scripts/p8_pagoda.py` → `results/phase8/pagoda_estimate.json`. Layer counts follow Pagoda §6.1
with FP32 bytes; architectures are from `sim/grasp_nets.py`; inputs are the frozen ones.

| Network (input) | W | Q | Roofline time | Dynamic energy ε_flop·W + ε_mop·Q | + π0·T at roofline time | Frozen value [A] |
|---|---|---|---|---|---|---|
| GR-ConvNet, Jacquard-depth, 32 ch (1×224×224) | 21.3 GFLOP | 271 MB | 1.65 ms (memory-bound) | **0.12 J** | 0.15 J | 1.15 J (23 W × 50 ms), light; 0.93 J (9.31 W × 100 ms), industrial |
| GG-CNN2 (1×300×300) | 3.18 GFLOP | 178 MB | 1.09 ms (memory-bound) | **0.038 J** | 0.057 J | 0.60 J (20 W CPU × 30 ms), light |

- **CALCULATED from a preprint model.** These are reported beside the frozen ASSUMED values, which are **not
  replaced**.
- Pagoda's model puts GR-ConvNet's inference energy about **10× below** the assumed 1.15 J.
- **Either way, inference is small beside the light robot's GPU wake cycle:** 23.9 J per pre-woken perception.

## 3. LLM inference on AGX Orin 64GB
arXiv:2506.09554 v2. **Status: PREPRINT**, the extended version of a short paper to appear at PAISE 2025 (IPDPS
workshop).
- Models: Phi-2 (2.7B), Llama-3.1-8B, Mistral-Small-24B, DeepSeek-R1-Distill-Qwen-32B. MAXN plus 8 custom modes.
  Power from jtop, sampled every 2 s.
- **Average power and energy are printed only in plots** (Figs. 4, 5, 10), so no number is usable.
- The text gives only relative values, for example "power cut ≈28%" at GPU 800 MHz.
- Table 4 batch latencies (header "ms", but the text uses seconds; units unclear): Llama-3.1-8B at batch 1, 6.37;
  Phi-2, 3.73.
- **Use:** only as a qualitative anchor that VLA-scale (billions of parameters) language models on AGX Orin take
  seconds per request. **No energy anchor can be taken from it.**
