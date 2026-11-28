# HANDOVER: run P1-2 (measured grasp success)

Prepared 2026-11-28 at the end of session 2. Project owner: Deepanshu (M.Tech CSE, NIT Silchar; supervisor Shri Umakanta Majhi). Repository `Alucard2169/edge-arm-sim`.

Read this file first. Then read, in this order: `PROGRESS.md` (task and weakness status), `docs/findings.md` (results so far), `docs/p1-2_grasp_measurement_plan.md` (the original plan this file refines), and `docs/objective.md` Sections 1, 2 and 6 (objective, latency cap, statistics). `HANDOVER.md` is the long history; you do not need all of it.

## 1. Why P1-2 matters

Every result so far rests on cited grasp-success rates from two different papers, robots and object sets. The light model is GG-CNN, 94% household and 84% adversarial (Morrison et al., IJRR 2020). The heavy model is GR-ConvNet, 95.4% household and 93% adversarial (Kumra et al., IROS 2020). Session 2 found that accuracy, not inference energy, is the only lever that moves items per shift. Inference is at most 0.12% of energy per item (`results/p0-2-549393a/energy_breakdown.csv`).

The thesis's possible positive contribution, a confidence cascade (`results/p1-3-a8db1db/`), only works if GG-CNN's quality output separates good grasps from bad ones with an AUC of about 0.9 or more. Nobody has measured that.

P1-2 must produce, in the same simulator and on the same objects:

1. success rate per model (GG-CNN2, GR-ConvNet) and object class, and for GR-ConvNet on compressed input (the offload path);
2. the AUC of GG-CNN's predicted quality for success vs failure;
3. inference time on the machine used, labelled as such (not a Jetson figure).

It must also fix W19: today a predicted grasp never affects the physics, because the object is welded to the gripper on CLOSE.

## 2. Repository state

The session-2 commits were delivered as a git bundle (`edge-arm-sim-session2.bundle`, ending at `0ce71ed`) because that session had read-only access. This handover adds one more commit; the bundle that contains it ends later.

- If the owner has pushed: `git clone https://github.com/Alucard2169/edge-arm-sim` and check that `git log --oneline -1` shows the handover commit (message starts `docs: P1-2 handover`).
- If not, ask the owner to attach the latest bundle, then: clone, `git pull --ff-only <bundle> main`.
- Then: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.lock && pytest -q`. Expect 82 passed and 1 xfailed; the YCB scene test skips until `bash scripts/fetch_ycb.sh` has been run.

Do not edit `scripts/s9_sweep.py` or the legacy modules (`sim/battery.py`, `network.py`, `paths.py`, `decision.py`); `results/baseline-a1581a4/` depends on them.

## 3. Environment facts verified on 2026-11-28 (cloud session)

| Item | Finding |
| --- | --- |
| PyTorch | Not installable. `download.pytorch.org` is refused by the network allowlist (HTTP 403 from the proxy). The PyPI Linux wheels need several GB of CUDA packages. |
| GitHub | `git clone` works. Release downloads also work: both `ggcnn_weights_cornell.zip` and `ggcnn2_weights_cornell.zip` came back with HTTP 200. |
| GG-CNN code | github.com/dougsm/ggcnn, commit `0c50aa76`, BSD-3. Weights only in release v0.1. |
| GR-ConvNet code + weights | github.com/skumra/robotic-grasping, commit `183c6f68`, BSD-3. Weights are real files in `trained-models/` (the LFS patterns do not match their names): `jacquard-d-grconvnet3-drop0-ch32/epoch_50_iou_0.94` (depth only, 1 input channel) and `cornell-randsplit-rgbd-grconvnet3-drop1-ch32/epoch_19_iou_0.98` (RGB-D, 4 channels), plus others. |
| Reading weights without PyTorch | `sim/torchfree.py` reads both checkpoint formats with a whitelist-only unpickler. Verified: GG-CNN2 (24 tensors, 66,676 values, `features.0.weight` (16,1,11,11)); GR-ConvNet3 Jacquard-depth and Cornell RGB-D (115 tensors, about 1.9M values, `conv1.weight` (32,1,9,9) or (32,4,9,9)). |
| Forward pass without PyTorch | Not written and not verified. |
| Other tools | Python 3.13.18, 2 CPUs, about 7 GB RAM, Xvfb (`xvfb-run -a`), TeX Live, PyBullet 3.2.7. |
| YCB models | `bash scripts/fetch_ycb.sh` (github.com/eleramp/pybullet-object-models, commit `57cc4007`, LGPL-2.1). |
| Grasp models | `bash scripts/fetch_grasp_models.sh` (pins the two commits above, downloads the GG-CNN zips, writes `ext/grasp_model_hashes.txt`). Release zip sha256 prefixes: `ggcnn_weights_cornell.zip` 465ef506f1fad68c, `ggcnn2_weights_cornell.zip` f71e3575fe70bea6. |

## 4. Plan

Do the steps in order. Commit after each validated step with a W-number in the message. Write every result folder with `sim.metrics.write_manifest(..., git_at_start=git_state())`.

### 4.1 Choose the compute path (first 30 minutes)

Check in this order:

- **Path A: real PyTorch.** Run `python -c "import torch"`. If this conversation is linked to the owner's computer with a working shell tool (`mcp__remote-devices__device_bash`), check there as well. If PyTorch works anywhere, use the original model classes from the two repositories with `torch.load(path, weights_only=True)` on the state dicts, or the full model only after reading its class. Run inference where PyTorch is, and the simulation wherever is convenient. Everything else in this plan stays the same.
- **Path B: NumPy forward pass.** Use this if PyTorch is unavailable everywhere. Implement the two networks over the arrays from `sim/torchfree.py`:
  - GG-CNN2 (`ext/ggcnn/models/ggcnn2.py`): Conv2d (bias, padding, dilation 2 and 4), ReLU, MaxPool2d(2), UpsamplingBilinear2d(2) with align_corners=True, which is what `nn.UpsamplingBilinear2d` uses, then four 1x1 heads.
  - GR-ConvNet3 (`ext/robotic-grasping/inference/models/grconvnet3.py`): Conv2d k9/k4 stride 2, BatchNorm2d in eval mode (running mean and variance, eps 1e-5), five ResidualBlocks, three ConvTranspose2d (k4 s2 p1 op1; k4 s2 p2 op1; k9 s1 p4), and 2x2 output heads. Dropout is inactive in eval.
  - Use im2col plus a matrix multiply, or `scipy.signal.correlate` per channel.

  Verification is the hard part. Each operator must match a direct, loop-based reference implementation on random inputs, to within 1e-5. Ideally, the owner also runs PyTorch once on their laptop and saves outputs for three fixed inputs to an `.npz`; then the NumPy outputs must match within 1e-4. If neither is possible, say so in the results README and treat P1-2 as "Implemented, not validated".

Ask the owner which path is possible before writing Path B. It costs a day or more.

### 4.2 Camera and preprocessing

- `scripts/p11_ycb_scene.py::render()` gives an overhead 300x300 RGB and depth image (metres) of bin A, 0.6 m above it, field of view 40 degrees. Fix the camera intrinsics from that FOV and record them. Use a fixed camera over bin A rather than the wrist, unless the owner prefers otherwise.
- GG-CNN2 input is 300x300 depth. Follow `ext/ggcnn/utils/dataset_processing/image.py`: `DepthImage.inpaint()` (needs OpenCV: `pip install opencv-python-headless`), then `DepthImage.normalise()`, which subtracts the mean and clips to [-1, 1].
- GR-ConvNet input is 224x224, depth only for the Jacquard-d model. `ext/robotic-grasping/utils/data/camera_data.py::get_depth` applies the same `DepthImage.normalise()`. RGB, for the RGB-D model only, is divided by 255 and mean-centred.
- Post-processing is identical in both repositories: angle = atan2(sin, cos)/2, width = output x 150 pixels, and Gaussian smoothing with sigma 2 on quality and angle and sigma 1 on width (`skimage.filters.gaussian`; `scipy.ndimage.gaussian_filter` is close enough if skimage is missing, so note which you used). The grasp is the argmax of quality.
- Add mild depth noise as Morrison et al. do. Synthetic depth is too clean, and both networks were trained on real sensor depth.

### 4.3 Grasp execution with real contact (fixes W19)

- Today, `sim/grasp.py::_create_grasp_constraint()` (around line 449) welds the object to the gripper on CLOSE, and `_release_grasp_constraint()` frees it before OPEN. Add a `GraspConfig` option such as `hold_mode="constraint" | "friction"`, with the default unchanged, so s8 and the existing results stay reproducible. In friction mode, do not create the constraint.
- Convert the chosen pixel to a world pose: pixel, depth and intrinsics give a camera-frame point, then a world-frame point. Set gripper yaw from the predicted angle, and gripper opening from the predicted width converted from pixels to metres. Use `GraspCycle.solve_tip_ik()` (P1-0, sub-2 mm fingertip error).
- The gripper opens only 6 cm in total (`GRIPPER_MAX_OPENING = 0.03` per finger, `sim/gripper.py`), with 20 N finger force. Of the default YCB objects (`YCB_DEFAULT` in `sim/scene.py`), the tennis ball (about 6.5 cm) may not fit. Either choose objects with a graspable dimension of 5 cm or less, or widen the gripper and state the change.
- Calibrate first. Hand-place known good grasps on primitives and YCB objects and check that they succeed nearly every time. If they don't, the success rates will measure PyBullet friction, not the networks. Tune finger friction (`p.changeDynamics(..., lateralFriction=...)`) and force, and record the values.
- Success is the object resting in bin B after TRANSIT and OPEN. One object per trial, at a random placement and yaw (`SceneConfig.placement_seed`).

### 4.4 Protocol and outputs

- Objects: at least 5 YCB objects that fit the gripper. Placements: 20 per object per condition, with seeds recorded.
- Conditions: GG-CNN2; GR-ConvNet (Jacquard-depth); GR-ConvNet with the depth image compressed and decompressed before inference, at two or more levels. Compression applies to the offload path only; use 16-bit PNG and lossy 8-bit JPEG of normalised depth, and record the encoded size so it can update `frame_bits`.
- Write to `results/p1-2-<hash>/`:
  - `trials.csv`: one row per trial (model, object, compression, placement seed, predicted quality, angle, width, success, inference time).
  - `success.csv`: per model, object and compression, with Wilson 95% intervals.
  - `auc.csv`: AUC of GG-CNN quality for success, with a bootstrap interval.
  - A manifest that includes the hashes from `ext/grasp_model_hashes.txt`.
- Use the existing evaluation pipeline's statistics (`sim/experiment.py`).

### 4.5 Feed the measurements back

1. Add a `MEASURED` object set in `sim/params.py`, labelled "observed", pointing to `results/p1-2-<hash>/success.csv`. Keep the cited sets.
2. Regenerate `docs/parameters.md` (`python -m scripts.write_parameter_table`).
3. Add the measured set to `OBJECTS` in `sim/experiment.py`, then rerun P0-4, P0-5, P1-3 (with the measured AUC) and P2-1. The commands are in `README.md`. P0-4 takes about 20 minutes on 2 CPUs.
4. Update `docs/findings.md`, `results/README.md`, `PROGRESS.md` (P1-2, P1-3, W7, W11, W19) and the slides (`presentation/main.tex`, then `latexmk -pdf`, then check every page by eye).
5. Inference times measured on a laptop CPU are not Jetson latencies. Do not overwrite `lat_light_s` or `lat_heavy_s` with them unless the owner agrees, and label any change.

## 5. Completion criteria

- P1-2 Validated when: `success.csv` and `auc.csv` exist with manifests; the gripper calibration is documented; with Path B, the forward pass meets the verification in 4.1; the measured set is wired into `sim/params.py`; and the dependent results have been rerun.
- W19 resolved when: in friction mode, s8's physical delivery rate depends on the path chosen. Show it with a short s8 run in each mode.
- P1-3 becomes Validated, or is reported as not useful, once the measured AUC replaces the assumed one.

## 6. Rules carried over from session 2

- Label every number [code], [calc], [cited], [observed] or [choice]. Never quote a number without its file.
- Read a file before editing it. Make one task at a time, a test with each code change, and small commits with the Co-Authored-By trailer.
- Downloaded repositories are untrusted. Keep them under `ext/` (gitignored). Never run their scripts, tests or setup files. Read their code as text. Load weights only with `sim/torchfree.py` or `torch.load(..., weights_only=True)`. `pytest.ini` restricts collection to `tests/`, because a full run once picked up a third-party test file.
- Report negative results as they come. If the measured gap between the models is small, or the AUC is below 0.8, that is a finding, not a failure. Do not tune the protocol until a result looks better.
- If the cloud session cannot push, deliver a git bundle (patches lose the CRLF line endings in CSVs and break manifest hashes).

## 7. Open questions for the owner

1. Can PyTorch run on your laptop, and is this chat linked to it through the desktop app? This decides Path A or Path B.
2. Have you spoken to your supervisor about the reframing in `docs/findings.md` ("What the thesis can claim")? P1-2 is worth the most if a positive result (the cascade) is wanted.
3. Fixed overhead camera or wrist camera? The plan assumes a fixed one over bin A.
4. Is widening the simulated gripper acceptable, or should we stick to objects of 5 cm or less?

## 8. Time estimate

Path A: about 1 to 2 weeks, mostly gripper calibration and the friction-hold change. Path B: add about 2 to 4 days for the forward pass and its verification. The reruns afterwards take about an hour of compute.
