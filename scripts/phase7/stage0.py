"""PHASE 7 STAGE 0 (owner-approved 2026-12-26; docs/phase7/plan.md §7). Exploratory, outside the thesis.

Frozen code (sim/, scripts/q3_pilot_tree.py, scripts/q8_crop_wall_trials.py, scripts/q10_final_trials.py,
scripts/q10b_final_analysis.py) is imported, never changed. Phase 7 only subclasses or wraps it here:
  - RecCycle: PilotCycle that also keeps a reference to itself (behaviour unchanged), so state-entry times can be read;
  - P7World: PilotWorld whose retract target can be switched to the F3 view pose (default = frozen clear pose);
  - PoseCamera: OverheadCamera with a moved eye and a rotated image axis (the F3 robot camera's true pose).

Scenes: the first 20 tuning scenes (tuning objects = even positions of the frozen sorted object list; seeds
2530-2544) in the frozen q10 main order. No scoring object is touched. Zero parking error everywhere.

Checks: (1) reproduction of the frozen q10 rows (arms e and L) by the phase 7 harness; (2) shift wrapper reproduces the
frozen 684.47 items; (3) views (F3 image vs station image, displaced-camera geometry, F2 marker corners);
(4) wall clearance along the F2 and F3 arm paths.
Measurements: F2 marker->clear and clear->marker arm times; F3 APPROACH from the view pose vs the clear pose, retract
to the view pose vs the clear pose (from each scene's lift pose), clear->view. Then the time checkpoint.

Pacing: q8 pace() (75/70 C polled every second; pause only on battery below 50%) before every forked run.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import subprocess
import time
from dataclasses import dataclass

import numpy as np
import pybullet as p

import scripts.q3_pilot_tree as PT
import scripts.q8_crop_wall_trials as Q
import scripts.q10_final_trials as F
import scripts.q10b_final_analysis as B
from sim.grasp import GraspConfig, GraspCycle, GraspTarget
from sim.grasp_perception import OverheadCamera, inpaint, mask_to_bin, noisy_depth

OUT = "results/phase7/stage0"
FROZEN = "results/q10-final/trials.jsonl"
TUNE_SEEDS = tuple(range(2530, 2545))
N_SCENES = 20
BASE_C = (1.0, 0.0)                  # AGV centre when parked (TrialConfig.park_x = 1.0) [code]
BRACKET = 0.10                       # F2 marker / F3 camera: offset from the tool axis, +x at yaw 0 [A, plan §4]
FLANGE = 0.07                        # GRIPPER_FINGERTIP_Z_OFFSET: flange above the fingertip [code]
VIEW_TIP = (1.40, 0.0, 0.425)        # F3: camera at (1.50, 0, 0.495) = the station camera's nominal pose [plan §4]
MARKER_TIP = (1.40, 0.0, 0.25)       # F2: marker plate centre at (1.50, 0, 0.32) [A, plan §4]
MARKER_SIDE = 0.05                   # [A]
DETECT_S = 0.05                      # F2 marker detection [A]
CAM_W = 3.5                          # F3 camera power during each attempt [A]
WALL_CLEAR = 0.003                   # Perceiver's wall clearance (CLEAR) [code]
FROZEN_ITEMS_LIGHT_PREWAKE = 684.4731763505346   # results/q10-final/analysis.json main.levels light:eee_prewake

CYCLES: list = []


class RecCycle(PT.PilotCycle):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        CYCLES.append(self)


PT.PilotCycle = RecCycle             # PilotWorld.attempt looks the class up by module global; behaviour unchanged


class P7World(PT.PilotWorld):
    retract_to = None                # None = frozen camera-clear pose; else (tip xyz, yaw)

    def _clear_camera_view_target(self):
        if self.retract_to is None:
            return super()._clear_camera_view_target()
        tip, yaw = self.retract_to
        cyc = GraspCycle(self.world, self.robot, self.scene, GraspConfig(hold_mode="friction"))
        q, _ = cyc.solve_tip_ik(np.array(tip, float), yaw=yaw)
        self.robot.arm.set_joint_positions(q)


@dataclass
class PoseCamera(OverheadCamera):
    eye_xy: tuple = (1.5, 0.0)
    yaw: float = 0.0

    def view_matrix(self):
        ex, ey = self.eye_xy
        return p.computeViewMatrix([ex, ey, self.height], [ex, ey, 0.0], [np.cos(self.yaw), np.sin(self.yaw), 0.0])


def moved_camera(cam, dx, dy, dpsi, c=BASE_C):
    """The nominal camera moved rigidly with the base: rotate by dpsi about the base centre, then translate."""
    ex, ey = cam.center_xy
    cs, sn = np.cos(dpsi), np.sin(dpsi)
    rx, ry = ex - c[0], ey - c[1]
    return PoseCamera(center_xy=cam.center_xy, height=cam.height, eye_xy=(c[0] + cs * rx - sn * ry + dx,
                                                                           c[1] + sn * rx + cs * ry + dy), yaw=dpsi)


def apply_error(xy, dx, dy, dpsi, c=BASE_C):
    """Rigid planar motion of a point; exact identity at zero error (delta form)."""
    if dx == 0.0 and dy == 0.0 and dpsi == 0.0:
        return tuple(xy)
    cs, sn = np.cos(dpsi), np.sin(dpsi)
    rx, ry = xy[0] - c[0], xy[1] - c[1]
    return (xy[0] + (cs - 1) * rx - sn * ry + dx, xy[1] + sn * rx + (cs - 1) * ry + dy)


def move_grasp(g, dx, dy, dpsi, c=BASE_C):
    if dx == 0.0 and dy == 0.0 and dpsi == 0.0:
        return g
    return GraspTarget(xy=apply_error(g.xy, dx, dy, dpsi, c), yaw=g.yaw + dpsi, tip_z=g.tip_z, opening_m=g.opening_m)


# ------------------------------------------------------------------ helpers in the trial world

def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def move_to(w, tip, yaw, sample_every=8):
    """Command the arm to a fingertip pose (tool down) and run until it arrives, with the frozen _retract criterion
    (max joint error < 0.02 rad, 15 s timeout). Returns (sim seconds, arm-moving seconds, sampled joint configs)."""
    arm = w.robot.arm
    cyc = GraspCycle(w.world, w.robot, w.scene, GraspConfig(hold_mode="friction"))
    with quiet():
        q, _ = cyc.solve_tip_ik(np.array(tip, float), yaw=yaw)
    arm.set_joint_positions(q)
    t0 = w.world.sim_time
    w.measuring, w.moving_s = True, 0.0
    qs, n = [], [0]
    t_end = t0 + PT.RETRACT_TIMEOUT_S

    def stop():
        n[0] += 1
        cur = arm.get_joint_positions()
        if n[0] % sample_every == 0:
            qs.append(cur.copy())
        return float(np.max(np.abs(cur - arm._target_q))) < 0.02 or w.world.sim_time >= t_end
    w.world.run_for(PT.RETRACT_TIMEOUT_S, should_stop=stop)
    w.measuring = False
    qs.append(arm.get_joint_positions().copy())
    return w.world.sim_time - t0, w.moving_s, qs


def tool_pose_error(w, tip, yaw):
    """Where the bracket point (camera or marker) actually is, against where it was commanded."""
    ls = p.getLinkState(w.robot.arm.body_id, w.robot.arm.ee_link_index, computeForwardKinematics=True,
                        physicsClientId=w.world.client_id)
    want_flange = np.array([tip[0], tip[1], tip[2] + FLANGE])
    q_want = p.getQuaternionFromEuler([np.pi, 0.0, float(yaw)])
    d_ang = np.degrees(2 * np.arccos(min(1.0, abs(float(np.dot(ls[5], q_want))))))
    return {"flange_pos_err_mm": float(1000 * np.linalg.norm(np.array(ls[4]) - want_flange)), "orient_err_deg": float(d_ang)}


def min_wall_dist(per, qs, opening):
    """Perceiver._min_dist searches 50 mm; nothing found is reported as 50 (meaning at least 50 mm)."""
    return float(min(min(per._min_dist(q, opening), 0.05) for q in qs))


def robot_depth(w, per, ns, true_cam):
    """F3 robot camera: render from its true pose; mask with the believed (nominal) camera; noise; inpaint."""
    _, d = true_cam.render(w.world.client_id)
    d = mask_to_bin(d, per.cam_e, w.scene.cfg.bin_a)
    return inpaint(noisy_depth(d, np.random.default_rng(ns)))


def footprint_mask(per, w):
    _, d = per.cam_e.render(w.world.client_id)
    pts = per.cam_e.deproject(d)
    b = w.scene.cfg.bin_a
    return ((np.abs(pts[..., 0] - b.center_xy[0]) < b.inner_size[0] / 2)
            & (np.abs(pts[..., 1] - b.center_xy[1]) < b.inner_size[1] / 2))


def robot_ids(w):
    return {w.robot.arm.body_id, w.robot.arm.gripper.body_id, w.robot.agv.body_id}


def transit_of(cyc):
    tr = 0.0
    if cyc.t_of("transit") is not None and cyc.t_of("approach_drop") is not None:
        tr += cyc.t_of("approach_drop") - cyc.t_of("transit")
    if cyc.t_of("return_home") is not None and cyc.t_of("done") is not None:
        tr += cyc.t_of("done") - cyc.t_of("return_home")
    return tr


def run_item_p7(w, per, arm, oi, ps, flow="F0", err=(0.0, 0.0, 0.0)):
    """One item as scripts/q10_final_trials.run_item, with the phase 7 parking error applied to the executed grasp.
    flow F0: frozen (station camera, retract to the clear pose). flow F3: robot camera at the view pose, the image there
    is the grasp image, grasp directly, retract to the view pose. Extra per-attempt timing fields from the cycle."""
    rows = []
    extra = {}
    if flow == "F3":
        w.retract_to = (VIEW_TIP, 0.0)
        t, mv, qs = move_to(w, VIEW_TIP, 0.0)
        extra = {"clear_to_view_s": t, "clear_to_view_moving_s": mv, "clear_to_view_min_wall_mm": 1000 * min_wall_dist(per, qs, 0.06),
                 **{"view_" + k: v for k, v in tool_pose_error(w, VIEW_TIP, 0.0).items()}}
    for k in range(3):
        ns = F.nseed(oi, ps, k)
        if flow == "F3":
            cam_true = per.cam_e if tuple(err) == (0.0, 0.0, 0.0) else moved_camera(per.cam_e, *err)
            d = robot_depth(w, per, ns, cam_true)
            g, info = per.grasp(d, "e") if arm == "e" else F.grasp_L(per, d, per.cam_e)
        else:
            g, info = F.perceive(arm, w, per, ns)
        row = {"attempt": k, "noise_seed": ns}
        row.update({kk: vv for kk, vv in info.items() if kk != "infer_s"})
        row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], yaw_deg=float(np.degrees(g.yaw)), tip_z=g.tip_z, opening_m=g.opening_m)
        g_exec = move_grasp(g, *err)          # the base error moves the executed grasp (for F3 too: the arm moves with it)
        t0 = w.world.sim_time
        with quiet():
            res, _ = w.attempt(g_exec, save_state=False)
        cyc = CYCLES[-1]
        row.update(res)
        if cyc.t_of("approach") is not None and cyc.t_of("descend") is not None:
            row["approach_s"] = cyc.t_of("descend") - cyc.t_of("approach")
        if res.get("outcome") != "success" and "duration_s" in res:
            row["retract_s"] = res["duration_s"] + transit_of(cyc) - (cyc.entries[-1][1] - t0)
        rows.append(row)
        if res["outcome"] in ("success", "lost", "error") or res.get("retriable") is False:
            break
    return {"rows": rows, "extra": extra}


def lift_retract(w, per, g, to_view):
    """From the lift pose over grasp g (gripper open), time the retract to the clear pose or the view pose."""
    lift_tip = (g["grasp_x"], g["grasp_y"], w.scene.cfg.bin_a.wall_thickness + GraspConfig().lift_height)
    move_to(w, lift_tip, np.radians(g["yaw_deg"]))
    w.robot.arm.gripper.open()
    target = (VIEW_TIP, 0.0) if to_view else None
    w.retract_to = target
    tip = VIEW_TIP if to_view else (w.cfg.park_x + w.cfg.arm_mount_forward_m + 0.15, 0.0, 0.35)
    t, mv, qs = move_to(w, tip, 0.0)
    return {"s": t, "moving_s": mv, "min_wall_mm": 1000 * min_wall_dist(per, qs, 0.06)}


def f2_paths(w, per):
    """F2: clear -> marker (variant), marker visibility, marker -> clear (main)."""
    clear_tip = (w.cfg.park_x + w.cfg.arm_mount_forward_m + 0.15, 0.0, 0.35)
    t_cm, mv_cm, qs1 = move_to(w, MARKER_TIP, 0.0)
    pose = tool_pose_error(w, MARKER_TIP, 0.0)
    ls = p.getLinkState(w.robot.arm.body_id, w.robot.arm.ee_link_index, computeForwardKinematics=True,
                        physicsClientId=w.world.client_id)
    mc = np.array(ls[4]) + np.array([BRACKET, 0.0, 0.0])
    cam = per.cam_e
    eye = [cam.center_xy[0], cam.center_xy[1], cam.height]
    half_fov = np.tan(np.radians(cam.fov_deg / 2))
    corners, vis = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cpt = mc + np.array([sx * MARKER_SIDE / 2, sy * MARKER_SIDE / 2, 0.001])
            hit = p.rayTest(eye, cpt.tolist(), physicsClientId=w.world.client_id)[0][0]
            in_img = (abs(cpt[0] - eye[0]) <= (eye[2] - cpt[2]) * half_fov and abs(cpt[1] - eye[1]) <= (eye[2] - cpt[2]) * half_fov)
            corners.append(cpt.tolist())
            vis.append(bool(hit == -1 and in_img))
    t_mc, mv_mc, qs2 = move_to(w, clear_tip, 0.0)
    return {"clear_to_marker_s": t_cm, "clear_to_marker_moving_s": mv_cm, "marker_to_clear_s": t_mc,
            "marker_to_clear_moving_s": mv_mc, "marker_centre": mc.tolist(), "marker_corners_visible": vis,
            "min_wall_mm": 1000 * min(min_wall_dist(per, qs1, 0.06), min_wall_dist(per, qs2, 0.06)),
            **{"marker_" + k: v for k, v in pose.items()}}


def view_checks(w, per):
    """F3 view at zero error equals the station view inside the bin footprint; displaced-camera geometry."""
    inside = footprint_mask(per, w)
    _, d_station = per.cam_e.render(w.world.client_id)        # arm at the camera-clear pose (frozen start)
    out = {}
    t, _, _ = move_to(w, VIEW_TIP, 0.0)
    _, d_view = per.cam_e.render(w.world.client_id)            # robot camera at its nominal pose, arm at the view pose
    seg = per.cam_e.segmentation(w.world.client_id)
    out["f3_view_robot_ids_in_footprint"] = sorted(robot_ids(w) & set(np.unique(seg[inside]).tolist()))
    out["f3_view_max_depth_diff_in_footprint_m"] = float(np.max(np.abs(d_view[inside] - d_station[inside])))
    out["f3_view_any_robot_pixel_in_image"] = bool(robot_ids(w) & set(np.unique(seg).tolist()))
    floor_d = per.cam_e.height - per.floor
    b = w.scene.cfg.bin_a

    def obj_sel(pts):       # object points: inside the inner footprint (5 mm margin), at least 5 mm above the floor
        return ((np.abs(pts[..., 0] - b.center_xy[0]) < b.inner_size[0] / 2 - 0.005)
                & (np.abs(pts[..., 1] - b.center_xy[1]) < b.inner_size[1] / 2 - 0.005) & (pts[..., 2] > per.floor + Q.OBJ_ABOVE))
    p0 = per.cam_e.deproject(d_station)
    c_true0 = p0[obj_sel(p0)][:, :2].mean(0)
    for name, err in (("dx10mm", (0.010, 0.0, 0.0)), ("yaw1deg", (0.0, 0.0, np.radians(1.0)))):
        cam = moved_camera(per.cam_e, *err)
        _, d = cam.render(w.world.client_id)
        pt = cam.deproject(d)
        sel = obj_sel(pt)
        c_true = pt[sel][:, :2].mean(0)
        c_bel = per.cam_e.deproject(d)[sel][:, :2].mean(0)
        # expected belief = inverse error applied to the true centroid
        dx, dy, dpsi = err
        cs, sn = np.cos(-dpsi), np.sin(-dpsi)
        tx, ty = c_true[0] - dx - BASE_C[0], c_true[1] - dy - BASE_C[1]
        exp_bel = np.array([BASE_C[0] + cs * tx - sn * ty, BASE_C[1] + sn * tx + cs * ty])
        out[name] = {"world_centroid_vs_nominal_mm": float(1000 * np.linalg.norm(c_true - c_true0)),
                     "belief_vs_expected_mm": float(1000 * np.linalg.norm(c_bel - exp_bel)),
                     "belief_shift_mm": (1000 * (c_bel - c_true)).tolist()}
    return out


# ------------------------------------------------------------------ scenes and frozen rows

def setup():
    rows = [json.loads(ln) for ln in open(FROZEN)]
    rows = [r for r in rows if r.get("kind") == "final"]
    objs = sorted({(r["object"], r["obj_index"]) for r in rows})
    tune = {o for i, (o, _) in enumerate(objs) if i % 2 == 0}
    scenes = [(o, oi, ps) for o, oi in objs for ps in F.MAIN_SEEDS]
    order = [scenes[i] for i in np.random.default_rng(F.ORDER_SEED).permutation(len(scenes))]
    s0 = [s for s in order if s[0] in tune and s[2] in TUNE_SEEDS][:N_SCENES]
    by = {}
    for r in rows:
        by.setdefault((r["object"], int(r["ps"]), r["arm"]), []).append(r)
    return s0, by, rows


def compare(mine, frozen):
    fz = sorted(frozen, key=lambda r: r["attempt"])
    if len(mine) != len(fz):
        return {"same_n": False, "outcome": False, "grasp": False, "final_pose": False, "duration": False}
    oc = all(a["outcome"] == b["outcome"] for a, b in zip(mine, fz))
    gr = all(abs(a["grasp_x"] - b["grasp_x"]) < 1e-9 and abs(a["grasp_y"] - b["grasp_y"]) < 1e-9
             and abs(a["yaw_deg"] - b["yaw_deg"]) < 1e-7 and abs(a["opening_m"] - b["opening_m"]) < 1e-12 for a, b in zip(mine, fz))
    fp = all(np.allclose(a.get("final_pose") or [0], b.get("final_pose") or [0], atol=1e-9) for a, b in zip(mine, fz))
    du = all(abs(a.get("duration_s", 0) - b.get("duration_s", 0)) < 1e-9 for a, b in zip(mine, fz))
    return {"same_n": True, "outcome": oc, "grasp": gr, "final_pose": fp, "duration": du}


# ------------------------------------------------------------------ shift model wrapper and checkpoint

_ORIG_COST = B.attempt_cost


def shift_items(extra, rn, P0, costs, t_type, mv_type):
    """items per shift with fix time added: item_s/item_mv once per item (attempt 0), attempt_s/attempt_mv every
    attempt, fail_s/fail_mv on every failed attempt; cam_w during each attempt (F3)."""
    def cost(m, gpu, c, tt, mt, k, y):
        t, e, lat = _ORIG_COST(m, gpu, c, tt, mt, k, y)
        Pbg = c["P_bg"] + B.gpu_base(c, gpu)
        dt = extra.get("attempt_s", 0.0) + (extra.get("fail_s", 0.0) if y != 0 else 0.0) + (extra.get("item_s", 0.0) if k == 0 else 0.0)
        dmv = extra.get("attempt_mv", 0.0) + (extra.get("fail_mv", 0.0) if y != 0 else 0.0) + (extra.get("item_mv", 0.0) if k == 0 else 0.0)
        t_att = t - (B.TRAVEL if (y in (0, 3) or k == 2) else 0.0)
        e = e + Pbg * dt + c["P_mv"] * dmv + extra.get("cam_w", 0.0) * (t_att + dt)
        return t + dt, e, lat
    B.attempt_cost = cost
    try:
        pol = B.main_policies()["eee_prewake" if costs[rn]["gating"] else "eee"]
        ev = B.evaluate(pol, P0, costs[rn], t_type, mv_type)
    finally:
        B.attempt_cost = _ORIG_COST
    return float(ev["items"][0]), float(ev["abandoned"][0])


CAPTURE_S = 1.0 / 30.0              # F2's extra marker image: one frame at 30 fps [A, plan §4]
TWELVE_S_SOURCE = ("assumed: sim/params.py TaskParams.motion_s = 12.0 s, labelled 'code' (FIXED_MOTION_TIME_S); its "
                   "note cites an s8 simulated cycle of 10.9-11.9 s (results/baseline-a1581a4/s8_adaptive_grasp_log.txt) "
                   "that includes two 4 s AGV legs; no real-robot or published value")


def checkpoint(meas, frozen_rows):
    """Owner's rules (plan §4, §7): the 2.571 stretch applies to arm motion only (frozen and new alike); capture,
    detection and perception are not stretched; the 12 s is assumed, so everything is given at 1x and 2.571x."""
    t_type, mv_type, scale = B.durations(frozen_rows)
    timing = json.load(open("results/q10-final/timing.json"))
    checks = B.mean_checks(frozen_rows)
    fb = float(np.mean([r["encoded_bytes"] for r in frozen_rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: B.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    _, _, C = B.tensor(frozen_rows)
    pooled = C.sum(0)
    P0 = {arm: (pooled[ai] / np.maximum(pooled[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(B.ARMS)}
    e_rates = P0["e"][0]
    reach, att, fail = 1.0, 0.0, 0.0          # expected attempts and failed attempts per item, e-e-e at zero error
    for k in range(3):
        att += reach
        fail += reach * (1 - e_rates[k, 0])
        reach *= 1 - e_rates[k, 0] - e_rates[k, 3]
    raw = {"F2_arm_marker_to_clear_s": meas["f2_marker_to_clear_s"], "F2_arm_marker_to_clear_moving_s": meas["f2_marker_to_clear_moving_s"],
           "F2_variant_arm_clear_to_marker_s": meas["f2_clear_to_marker_s"], "F2_variant_arm_clear_to_marker_moving_s": meas["f2_clear_to_marker_moving_s"],
           "F3_arm_per_attempt_approach_diff_s": meas["f3_d_approach_s"],
           "F3_arm_per_failed_attempt_retract_diff_s": meas["f3_d_retract_s"], "F3_arm_per_failed_attempt_retract_diff_moving_s": meas["f3_d_retract_moving_s"],
           "F3_variant_arm_clear_to_view_s": meas["f3_clear_to_view_s"], "F3_variant_arm_clear_to_view_moving_s": meas["f3_clear_to_view_moving_s"],
           "F2_capture_s": CAPTURE_S, "F2_detection_s": DETECT_S, "F3_capture_s": 0.0, "F3_detection_s": 0.0}
    out = {"stretch": scale, "twelve_s_source": TWELVE_S_SOURCE, "expected_attempts_per_item": att,
           "expected_failed_attempts_per_item": fail, "raw_sim_components": raw, "by_stretch": {}}
    for label, s in (("1x", 1.0), ("2.571x", scale)):
        tt, mt = (t_type, mv_type) if s == scale else (t_type / scale, mv_type / scale)
        a2 = s * raw["F2_arm_marker_to_clear_s"]
        a2v = s * raw["F2_variant_arm_clear_to_marker_s"]
        a3_att = s * raw["F3_arm_per_attempt_approach_diff_s"]
        a3_fail = s * raw["F3_arm_per_failed_attempt_retract_diff_s"]
        a3v = s * raw["F3_variant_arm_clear_to_view_s"]
        f2 = {"item_s": a2 + CAPTURE_S + DETECT_S, "item_mv": s * raw["F2_arm_marker_to_clear_moving_s"]}
        f2v = {"item_s": f2["item_s"] + a2v, "item_mv": f2["item_mv"] + s * raw["F2_variant_arm_clear_to_marker_moving_s"]}
        f3 = {"attempt_s": a3_att, "attempt_mv": a3_att, "fail_s": a3_fail,
              "fail_mv": s * raw["F3_arm_per_failed_attempt_retract_diff_moving_s"], "cam_w": CAM_W}
        f3v = dict(f3, item_s=a3v, item_mv=s * raw["F3_variant_arm_clear_to_view_moving_s"])
        visit = {"F2": {"arm_s": a2, "capture_s": CAPTURE_S, "detection_s": DETECT_S, "total_s": f2["item_s"]},
                 "F2_variant": {"arm_s": a2 + a2v, "capture_s": CAPTURE_S, "detection_s": DETECT_S, "total_s": f2v["item_s"]},
                 "F3": {"arm_s": att * a3_att + fail * a3_fail, "capture_s": 0.0, "detection_s": 0.0,
                        "total_s": att * a3_att + fail * a3_fail},
                 "F3_variant": {"arm_s": att * a3_att + fail * a3_fail + a3v, "capture_s": 0.0, "detection_s": 0.0,
                                "total_s": att * a3_att + fail * a3_fail + a3v}}
        blk = {"extra_time_per_visit": visit}
        for rn in ("light", "industrial"):
            i0, a0 = shift_items({}, rn, P0, costs, tt, mt)
            r = {"F0_items": i0, "F0_abandoned": a0}
            for name, ex in (("F2", f2), ("F3", f3), ("F2_variant", f2v), ("F3_variant", f3v)):
                r[name + "_items"] = shift_items(ex, rn, P0, costs, tt, mt)[0]
            r["delta_F2_vs_F3"] = r["F2_items"] / r["F3_items"] - 1
            r["delta_F2_vs_F3_variant"] = r["F2_variant_items"] / r["F3_variant_items"] - 1
            r["F2_vs_F0"] = r["F2_items"] / i0 - 1
            r["F3_vs_F0"] = r["F3_items"] / i0 - 1
            blk[rn] = r
        out["by_stretch"][label] = blk
    out["wrapper_reproduces_frozen"] = bool(abs(out["by_stretch"]["2.571x"]["light"]["F0_items"] - FROZEN_ITEMS_LIGHT_PREWAKE) < 1e-6)
    out["pause_for_review_10pct"] = {lab: bool(abs(b["light"]["delta_F2_vs_F3"]) > 0.10) for lab, b in out["by_stretch"].items()}
    out["pause_rule"] = "pause for the owner's review before tuning if |delta| > 10% at either stretch (light, main); not a stop"
    return out


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=N_SCENES)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--summarise-only", action="store_true",
                    help="rebuild stage0.json from the saved stage0_scenes.json and stage0_reproduction.json (no trials)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    s0, by, frozen_rows = setup()
    if a.summarise_only:
        scen = json.load(open(os.path.join(a.out, "stage0_scenes.json")))
        rep = json.load(open(os.path.join(a.out, "stage0_reproduction.json")))
        secs = json.load(open(os.path.join(a.out, "stage0_as_run.json")))["seconds"]
        res = summarise(scen, rep, frozen_rows, secs)
        json.dump(res, open(os.path.join(a.out, "stage0.json"), "w"), indent=1, default=float)
        print("written", os.path.join(a.out, "stage0.json"))
        return
    s0 = s0[:a.n]
    PT.nets()
    t0 = time.time()
    rows_path = os.path.join(a.out, "stage0_rows.jsonl")
    fo = open(rows_path, "w")
    rep, scen = [], []
    for si, (o, oi, ps) in enumerate(s0):
        with quiet():
            w = P7World([o], ps)
        per = Q.Perceiver(w)
        sc = {"object": o, "obj_index": oi, "ps": ps}
        for arm in ("e", "L"):
            Q.pace()
            st, out = PT.in_child(lambda arm=arm: run_item_p7(w, per, arm, oi, ps, "F0"))
            if st != "ok":
                sc[f"F0_{arm}_error"] = str(out)
                rep.append({"scene": [o, ps], "arm": arm, "error": True})
                continue
            cmp_ = compare(out["rows"], by[(o, ps, arm)])
            rep.append({"scene": [o, ps], "arm": arm, **cmp_})
            sc[f"F0_{arm}"] = out["rows"]
            for r in out["rows"]:
                fo.write(json.dumps({"flow": "F0", "arm": arm, **sc_key(sc), **r}, default=float) + "\n")
        Q.pace()
        st, out = PT.in_child(lambda: run_item_p7(w, per, "e", oi, ps, "F3"))
        if st == "ok":
            sc["F3_e"] = out["rows"]
            sc["F3_extra"] = out["extra"]
            for r in out["rows"]:
                fo.write(json.dumps({"flow": "F3", "arm": "e", **sc_key(sc), **r}, default=float) + "\n")
        else:
            sc["F3_error"] = str(out)
        g0 = sorted(by[(o, ps, "e")], key=lambda r: r["attempt"])[0]
        for tv in (False, True):
            Q.pace()
            st, out = PT.in_child(lambda tv=tv: lift_retract(w, per, g0, tv))
            sc["retract_to_view" if tv else "retract_to_clear"] = out if st == "ok" else {"error": str(out)}
        Q.pace()
        st, out = PT.in_child(lambda: f2_paths(w, per))
        sc["F2"] = out if st == "ok" else {"error": str(out)}
        if si < 3:
            st, out = PT.in_child(lambda: view_checks(w, per))
            sc["views"] = out if st == "ok" else {"error": str(out)}
        sc["min_wall_mm_clear_pose"] = 1000 * min(per._min_dist(w.robot.arm.get_joint_positions(), 0.06), 0.05)
        per.close()
        w.close()
        scen.append(sc)
        fo.flush()
        print(f"scene {si + 1}/{len(s0)} {o} {ps} done, {time.time() - t0:.0f} s, Tctl {PT.tctl()}", flush=True)
    fo.close()
    json.dump(scen, open(os.path.join(a.out, "stage0_scenes.json"), "w"), indent=1, default=float)
    json.dump(rep, open(os.path.join(a.out, "stage0_reproduction.json"), "w"), indent=1, default=float)
    res = summarise(scen, rep, frozen_rows, time.time() - t0)
    json.dump(res, open(os.path.join(a.out, "stage0.json"), "w"), indent=1, default=float)
    print(json.dumps({k: res[k] for k in ("pass", "checks", "measurements", "checkpoint")}, indent=1, default=float))


def sc_key(sc):
    return {"object": sc["object"], "obj_index": sc["obj_index"], "ps": sc["ps"]}


def summarise(scen, rep, frozen_rows, secs):
    ok = [r for r in rep if not r.get("error")]
    reprod = {arm: {"n": sum(r["arm"] == arm for r in rep),
                    **{k: sum(r["arm"] == arm and r.get(k, False) for r in ok) for k in ("same_n", "outcome", "grasp", "final_pose", "duration")}}
              for arm in ("e", "L")}
    # F3 vs F0 (e) attempt-0 pairs
    pairs, same_grasp, d_app = 0, 0, []
    f3_out_same = 0
    for sc in scen:
        if "F3_e" not in sc or "F0_e" not in sc:
            continue
        a0, b0 = sc["F0_e"][0], sc["F3_e"][0]
        pairs += 1
        # same grasp within 0.1 mm and 0.01 deg: F3's image is taken after the arm's move, while the object has
        # settled by micrometres, so the network's pose can differ in the last digits
        sg = abs(a0["grasp_x"] - b0["grasp_x"]) < 1e-4 and abs(a0["grasp_y"] - b0["grasp_y"]) < 1e-4 and abs(a0["yaw_deg"] - b0["yaw_deg"]) < 0.01
        same_grasp += sg
        f3_out_same += a0["outcome"] == b0["outcome"]
        if sg and "approach_s" in a0 and "approach_s" in b0:
            d_app.append(b0["approach_s"] - a0["approach_s"])
    d_ret = [sc["retract_to_view"]["s"] - sc["retract_to_clear"]["s"] for sc in scen
             if "s" in sc.get("retract_to_view", {}) and "s" in sc.get("retract_to_clear", {})]
    d_ret_mv = [sc["retract_to_view"]["moving_s"] - sc["retract_to_clear"]["moving_s"] for sc in scen
                if "s" in sc.get("retract_to_view", {}) and "s" in sc.get("retract_to_clear", {})]
    f2 = [sc["F2"] for sc in scen if "marker_to_clear_s" in sc.get("F2", {})]
    f3x = [sc["F3_extra"] for sc in scen if "F3_extra" in sc]

    def st(v):
        v = np.asarray(v, float)
        return {"n": int(v.size), "mean": float(v.mean()) if v.size else None, "min": float(v.min()) if v.size else None,
                "max": float(v.max()) if v.size else None}
    meas = {"f2_marker_to_clear_s": float(np.mean([x["marker_to_clear_s"] for x in f2])),
            "f2_marker_to_clear_moving_s": float(np.mean([x["marker_to_clear_moving_s"] for x in f2])),
            "f2_clear_to_marker_s": float(np.mean([x["clear_to_marker_s"] for x in f2])),
            "f2_clear_to_marker_moving_s": float(np.mean([x["clear_to_marker_moving_s"] for x in f2])),
            "f3_d_approach_s": float(np.mean(d_app)) if d_app else float("nan"),
            "f3_d_retract_s": float(np.mean(d_ret)), "f3_d_retract_moving_s": float(np.mean(d_ret_mv)),
            "f3_clear_to_view_s": float(np.mean([x["clear_to_view_s"] for x in f3x])),
            "f3_clear_to_view_moving_s": float(np.mean([x["clear_to_view_moving_s"] for x in f3x]))}
    detail = {"f2_marker_to_clear_s": st([x["marker_to_clear_s"] for x in f2]),
              "f2_clear_to_marker_s": st([x["clear_to_marker_s"] for x in f2]),
              "f3_d_approach_s": st(d_app), "f3_d_retract_s": st(d_ret),
              "f3_clear_to_view_s": st([x["clear_to_view_s"] for x in f3x]),
              "f3_attempt0_same_grasp_as_F0": {"n": pairs, "same": int(same_grasp)},
              "f3_attempt0_same_outcome_as_F0": {"n": pairs, "same": int(f3_out_same)},
              "view_pose_error": {"flange_mm_max": max(x["view_flange_pos_err_mm"] for x in f3x),
                                  "orient_deg_max": max(x["view_orient_err_deg"] for x in f3x)},
              "marker_pose_error": {"flange_mm_max": max(x["marker_flange_pos_err_mm"] for x in f2),
                                    "orient_deg_max": max(x["marker_orient_err_deg"] for x in f2)}}
    views = [sc["views"] for sc in scen if "views" in sc and "error" not in sc["views"]]
    walls = {"F2_path_min_mm": min(x["min_wall_mm"] for x in f2),
             "F3_clear_to_view_min_mm": min(x["clear_to_view_min_wall_mm"] for x in f3x),
             "F3_retract_to_view_min_mm": min(sc["retract_to_view"]["min_wall_mm"] for sc in scen if "min_wall_mm" in sc.get("retract_to_view", {})),
             "frozen_retract_to_clear_min_mm": min(sc["retract_to_clear"]["min_wall_mm"] for sc in scen if "min_wall_mm" in sc.get("retract_to_clear", {}))}
    checks = {"reproduction": reprod,
              "reproduction_pass": all(v["n"] == v["outcome"] == v["grasp"] == v["final_pose"] for v in reprod.values()),
              "views": views,
              "views_pass": bool(views) and all(not v["f3_view_robot_ids_in_footprint"] and v["f3_view_max_depth_diff_in_footprint_m"] < 1e-4
                                                and all(v[n]["belief_vs_expected_mm"] < 0.5 for n in ("dx10mm", "yaw1deg")) for v in views),
              "marker_corners_visible_all": all(all(x["marker_corners_visible"]) for x in f2),
              "walls_min_mm": walls,
              "walls_pass": all(v >= 1000 * WALL_CLEAR for v in walls.values()),
              "errors": [k for sc in scen for k in sc if k.endswith("error")] + [str(sc.get(k)) for sc in scen for k in ("retract_to_view", "retract_to_clear", "F2") if "error" in sc.get(k, {})]}
    cp = checkpoint(meas, frozen_rows)
    checks["shift_wrapper_reproduces_frozen"] = cp["wrapper_reproduces_frozen"]
    res = {"note": "phase 7 stage 0: tuning objects only, zero parking error; exploratory, outside the thesis",
           "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
           "scenes": [[sc["object"], sc["ps"]] for sc in scen], "seconds": secs,
           "checks": checks, "measurements_sim_s": meas, "measurements_detail": detail, "measurements": meas,
           "checkpoint": cp}
    res["pass"] = bool(checks["reproduction_pass"] and checks["views_pass"] and checks["marker_corners_visible_all"]
                       and checks["walls_pass"] and checks["shift_wrapper_reproduces_frozen"] and not checks["errors"])
    return res


if __name__ == "__main__":
    main()
