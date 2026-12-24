"""EXPLORATORY (owner, 2026-12-24): GR-ConvNet's central crop, a wall check, and room for learning.
Pilot seeds only (placement seeds 2000-2009, pilot noise seeds). Frozen code (sim/, scripts/q3_pilot_tree.py) is
imported, never changed. One process; pilot pacing (cool_down at 75/70 C); os.fork per trial as in the pilot.

Variants of GR-ConvNet (same network, same depth image, same noise seed):
  a  as in the pilot: central 224 x 224 crop (pixels 38-261), argmax quality      (scripts/q3_pilot_tree.py)
  b  224 x 224 crop centred on the object's depth centroid (object = depth > 5 mm above the bin floor);
     the image is padded with the known floor depth where the crop leaves the 300 x 300 frame
  c  as a, the best grasp for which no arm link (wrist included) or gripper part comes within 3 mm of a bin wall
     at the grasp pose (kinematic copy in a separate PyBullet client, trial IK; Perceiver); if none of the top
     150 checked clears, the unrestricted argmax (flagged)
  d  b and c together
  e  (owner's addition) d with the overhead camera raised to H_E, just enough for the 300 x 300 image to cover the
     whole inner bin plus 10 mm at the height of a typical object's top (TOP_Z, the median sensed grasp surface of
     the pilot's first attempts). The physics, the arm's camera-clear pose and everything else are unchanged: the
     depth image is rendered by a second camera at H_E with the same mask, noise and inpainting.

Pacing: stage fix started with the pilot's cool_down (75/70 C, 15 s poll, wait for AC power). It stopped on the AC
wait at 423 rows (laptop unplugged); the owner then set the rule "pause only when the battery is below 50%". The
stage was resumed (--resume: every recorded trial is skipped, a partly done state is rebuilt by replay and only its
missing trials are run) and it, like every later stage, uses pace(): 75/70 C polled every second, and a pause only
while on battery below 50%.

Stages:
  fix    post-failure states (pilot first failing seed, rebuilt by the pilot's replay with its pose check):
         152 near-wall states (centre < 50 mm from a wall) and 152 away states (method mix matched);
         b, c, d x 2 noise repeats on near states, x 1 on away states (pilot attempt-2 H noise seeds, so a is the
         pilot's own H rows); a re-run on 20 states as a determinism check
  fixe   e on the same states as fix (x 2 near, x 1 away), the states rebuilt again by replay
  first  first attempts: --variants (d, e) x 2 repeats (pilot H node-0 noise seeds) on 100 scenes (48 objects x
         seeds 2000-2001, plus 4 objects at 2002)
  cands  room for learning: on the same 100 scenes, 10 well-separated candidates from the chosen variant's
         quality map (on the object, wall-feasible if the variant checks walls), each run twice with a small
         position (<= 3 mm) and angle (<= 5 deg) change. Used only to choose a grasp (owner, 17:53 IST).
  confirm the picker's choice and the top-ranked grasp, 4 new runs each with shared new changes (owner's replaced
         go/no-go rule)
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import glob
import io
import json
import os
import time

import numpy as np
import pybullet as p

import scripts.q3_pilot_tree as PT
from sim.grasp import GraspTarget
from sim.grasp_perception import CROP_OFFSET, GRCONVNET_SIZE, normalise, post_process
from sim.gripper import GRIPPER_MAX_OPENING

BIN_C = (1.5, 0.0)
HALF = 0.15                     # inner half-size of bin A (m)
OBJ_ABOVE = 0.005               # object pixels: at least this far above the floor
CLEAR = 0.003                   # wall clearance for the gripper base and wrist
PAD = GRCONVNET_SIZE // 2
TOP_Z = 0.0554                  # median sensed surface z of the pilot's first-attempt H and L grasps (3,840 rows)
VIEW_MARGIN = 0.010
_F = (300 / 2) / np.tan(np.radians(20.0))
H_E = float(np.ceil(1000 * (TOP_Z + (HALF + VIEW_MARGIN) * _F / 150.0)) / 1000)   # 0.495 m


def battery_low(min_pct=50):
    """True when on battery with less than min_pct charge (owner, 2026-12-24: pause only then, not on AC loss)."""
    ac = "/sys/class/power_supply/AC/online"
    if os.path.exists(ac) and open(ac).read().strip() == "1":
        return False
    caps = glob.glob("/sys/class/power_supply/BAT*/capacity")
    return bool(caps) and int(open(caps[0]).read().strip()) < min_pct


def pace(hi=75.0, lo=70.0, poll=1.0):
    """Pause at Tctl >= 75 C until below 70 C (the pilot's rule), polled every second; and pause while on battery
    below 50% (owner, 2026-12-24, replacing the wait for AC power)."""
    t = PT.tctl()
    if t is not None and t >= hi:
        while (PT.tctl() or 0) >= lo:
            time.sleep(poll)
    while battery_low():
        time.sleep(15.0)


def dmin(x, y):
    return min(x - (BIN_C[0] - HALF), (BIN_C[0] + HALF) - x, y - (BIN_C[1] - HALF), (BIN_C[1] + HALF) - y)


# ------------------------------------------------------------------ inputs

def pilot_rows(trials_dir):
    rows = [json.loads(ln) for fn in sorted(glob.glob(os.path.join(trials_dir, "*.jsonl"))) if "clutter" not in fn
            for ln in open(fn)]
    return [r for r in rows if "outcome" in r and r.get("kind") == "pilot"]


def pick_states(rows, seed=13):
    st = {}
    for r in rows:
        if r.get("state_saved") and not r["history"] and r["option"] in ("H", "L"):
            k = (r["object"], r["placement_seed"], r["option"])
            if k not in st or r["rep"] < st[k]["rep"]:
                st[k] = r
    out = []
    for (o, s, m), r in sorted(st.items()):
        d = dmin(*r["final_pose"][:2])
        out.append({"object": o, "obj_index": r["obj_index"], "ps": s, "first": m, "nseed": r["noise_seed"], "rep": r["rep"],
                    "outcome": r["outcome"], "final_pose": r["final_pose"], "d_mm": 1000 * d, "near": d < 0.05})
    near = [x for x in out if x["near"]]
    rng = np.random.default_rng(seed)
    away = []
    for m in ("H", "L"):
        pool = [x for x in out if not x["near"] and x["first"] == m]
        k = sum(1 for x in near if x["first"] == m)
        away += [pool[i] for i in sorted(rng.choice(len(pool), size=min(k, len(pool)), replace=False))]
    return near, away


def scenes_100(rows, seed=12):
    objs = sorted({(r["object"], r["obj_index"]) for r in rows})
    sc = [(o, i, s) for o, i in objs for s in (2000, 2001)]
    extra = np.random.default_rng(seed).choice(len(objs), size=100 - len(sc), replace=False)
    sc += [(objs[j][0], objs[j][1], 2002) for j in sorted(extra)]
    return sc


# ------------------------------------------------------------------ perception variants

class Perceiver:
    """GR-ConvNet maps for variants a-d, grasp targets, and the wall check.
    Wall check: a separate DIRECT PyBullet client holds a kinematic copy of the xArm 6, the gripper and bin A's
    four walls. For a grasp, the trial arm's own IK (read-only query) gives the joint angles at the grasp pose;
    the copy is set to them, and the grasp is rejected if any arm link or the gripper comes within CLEAR of a
    wall. The trial's physics is never touched."""

    def __init__(self, w):
        import pybullet_data
        from sim.arm import XARM6_URDF_RELPATH
        from sim.gripper import GRIPPER_URDF_PATH
        self.w = w
        cid = w.world.client_id
        from sim.grasp_perception import OverheadCamera
        self.cam = w.camera
        self.cam_e = OverheadCamera(w.camera.center_xy, height=H_E)
        self._vinv = {id(c): np.linalg.inv(np.array(c.view_matrix()).reshape(4, 4, order="F")) for c in (self.cam, self.cam_e)}
        self.cfg = w.cfg
        self.floor = w.scene.cfg.bin_a.wall_thickness
        arm = w.robot.arm
        self.sh = p.connect(p.DIRECT)
        bp, bo = p.getBasePositionAndOrientation(arm.body_id, physicsClientId=cid)
        self.sh_arm = p.loadURDF(os.path.join(pybullet_data.getDataPath(), XARM6_URDF_RELPATH), basePosition=bp,
                                 baseOrientation=bo, useFixedBase=True, physicsClientId=self.sh)
        gp, go = p.getBasePositionAndOrientation(arm.gripper.body_id, physicsClientId=cid)
        self.sh_grip = p.loadURDF(GRIPPER_URDF_PATH, basePosition=gp, baseOrientation=go, useFixedBase=True,
                                  physicsClientId=self.sh)
        self.walls = []
        for bid in w.scene.bin_a_ids:
            d = p.getCollisionShapeData(bid, -1, physicsClientId=cid)[0]
            dims = np.array(d[3])
            if dims[2] < 0.1:          # the floor slab
                continue
            pos, orn = p.getBasePositionAndOrientation(bid, physicsClientId=cid)
            cs = p.createCollisionShape(p.GEOM_BOX, halfExtents=(dims / 2).tolist(), physicsClientId=self.sh)
            self.walls.append(p.createMultiBody(0, cs, basePosition=pos, baseOrientation=orn, physicsClientId=self.sh))
        self.grip_fingers = [j for j in range(p.getNumJoints(self.sh_grip, physicsClientId=self.sh))]
        self.n_checks = 0

    def close(self):
        p.disconnect(self.sh)

    def depth_e(self, nseed):
        """As Trial.sensed_depth, from the raised camera: render, known-workspace mask, noise, inpainting."""
        from sim.grasp_perception import inpaint, mask_to_bin, noisy_depth
        _, d = self.cam_e.render(self.w.world.client_id)
        d = mask_to_bin(d, self.cam_e, self.w.scene.cfg.bin_a)
        return inpaint(noisy_depth(d, np.random.default_rng(nseed)))

    def view_e_clear(self):
        """Robot bodies seen inside the bin footprint by the raised camera (as Trial._check_view_clear)."""
        w = self.w
        seg = self.cam_e.segmentation(w.world.client_id)
        _, d = self.cam_e.render(w.world.client_id)
        pts = self.cam_e.deproject(d)
        b = w.scene.cfg.bin_a
        inside = (np.abs(pts[..., 0] - b.center_xy[0]) < b.inner_size[0] / 2) & (np.abs(pts[..., 1] - b.center_xy[1]) < b.inner_size[1] / 2)
        robot = {w.robot.arm.body_id, w.robot.arm.gripper.body_id, w.robot.agv.body_id}
        return sorted(robot & set(np.unique(seg[inside]).tolist()))

    def footprint(self):
        q0 = self.w.robot.arm.get_joint_positions()
        return {"wall_check": "kinematic copy of xArm 6 + gripper + 4 walls; trial arm IK at the grasp pose; reject if "
                              "any link is within %.0f mm of a wall" % (1000 * CLEAR),
                "n_walls": len(self.walls), "clear_pose_min_dist_m": self._min_dist(q0, 0.06)}

    def _min_dist(self, q, opening):
        arm = self.w.robot.arm
        for idx, val in zip(arm.joint_indices, q):
            p.resetJointState(self.sh_arm, idx, float(val), physicsClientId=self.sh)
        ls = p.getLinkState(self.sh_arm, arm.ee_link_index, computeForwardKinematics=True, physicsClientId=self.sh)
        gcfg = arm.gripper.cfg
        bpos, born = p.multiplyTransforms(ls[4], ls[5], list(gcfg.mount_offset),
                                          p.getQuaternionFromEuler(list(gcfg.mount_orientation_rpy)))
        p.resetBasePositionAndOrientation(self.sh_grip, bpos, born, physicsClientId=self.sh)
        for j, s in zip(self.grip_fingers, (1, 1)):
            p.resetJointState(self.sh_grip, j, s * opening / 2, physicsClientId=self.sh)
        dmin_ = np.inf
        for wb in self.walls:
            for body in (self.sh_arm, self.sh_grip):
                for c in p.getClosestPoints(body, wb, distance=0.05, physicsClientId=self.sh):
                    dmin_ = min(dmin_, c[8])
        return float(dmin_)

    def feasible(self, g):
        from sim.gripper import GRIPPER_FINGERTIP_Z_OFFSET
        self.n_checks += 1
        ee = [g.xy[0], g.xy[1], g.tip_z + GRIPPER_FINGERTIP_Z_OFFSET]
        q = self.w.robot.arm.solve_ik(ee, p.getQuaternionFromEuler([np.pi, 0.0, float(g.yaw)]), max_iterations=200)
        d = self._min_dist(q, g.opening_m)
        return d >= CLEAR, d

    def world_xy(self, rows, cols, z, cam):
        f = cam.focal_px
        x = (cols + 0.5 - cam.size / 2.0) * z / f
        y = -(rows + 0.5 - cam.size / 2.0) * z / f
        pts = np.stack([x, y, -z, np.ones_like(z)], axis=-1)
        return pts @ self._vinv[id(cam)].T

    def maps(self, depth, centred, cam=None):
        net = PT.nets()["grconvnet"]
        cam = cam or self.cam
        floor_d = cam.height - self.floor
        if centred:
            obj = depth < floor_d - OBJ_ABOVE
            rc, cc = (np.argwhere(obj).mean(0) if obj.any() else (149.5, 149.5))
            r0, c0 = int(round(rc)) - PAD, int(round(cc)) - PAD
        else:
            r0 = c0 = CROP_OFFSET
        padded = np.pad(depth, PAD, mode="constant", constant_values=floor_d)
        crop = padded[r0 + PAD:r0 + PAD + GRCONVNET_SIZE, c0 + PAD:c0 + PAD + GRCONVNET_SIZE]
        x = normalise(crop).astype(np.float32)
        import torch
        with torch.no_grad():
            t0 = time.perf_counter()
            outs = net(torch.from_numpy(x)[None, None])
            dt_ = time.perf_counter() - t0
        q, ang, wid = post_process(*(o[0, 0].numpy().astype(np.float64) for o in outs))
        rr, cc_ = np.indices(q.shape, dtype=np.float64)
        return {"q": q, "ang": ang, "w": wid, "rows": rr + r0, "cols": cc_ + c0, "z": crop, "r0": r0, "c0": c0, "infer_s": dt_,
                "cam": cam, "floor_d": floor_d}

    def target(self, m, i, j, d_xy=(0.0, 0.0), d_yaw=0.0):
        """As sim.grasp_perception.to_world + PilotWorld.network_grasp_masked, for any crop origin."""
        w = self.w
        r, c, z = np.array(m["rows"][i, j]), np.array(m["cols"][i, j]), np.array(m["z"][i, j])
        cam = m["cam"]
        cen = self.world_xy(r, c, z, cam)
        half = m["w"][i, j] / 2.0
        dc, dr = np.cos(m["ang"][i, j]) * half, -np.sin(m["ang"][i, j]) * half
        a = self.world_xy(r - dr, c - dc, z, cam)
        b = self.world_xy(r + dr, c + dc, z, cam)
        axis = b - a
        width_m = float(np.linalg.norm(axis[:2]))
        opening = float(np.clip(width_m + w.cfg.width_margin_m, 0.01, 2 * GRIPPER_MAX_OPENING))
        g = GraspTarget(xy=(float(cen[0]) + d_xy[0], float(cen[1]) + d_xy[1]), yaw=float(np.arctan2(axis[1], axis[0])) + d_yaw,
                        tip_z=w.tip_z(float(cen[2])), opening_m=opening)
        info = {"quality": float(m["q"][i, j]), "angle_rad": float(m["ang"][i, j]), "width_px": float(m["w"][i, j]),
                "width_m": width_m, "pixel_row": float(m["rows"][i, j]), "pixel_col": float(m["cols"][i, j]),
                "surface_z": float(cen[2]), "crop_r0": m["r0"], "crop_c0": m["c0"], "infer_s": m["infer_s"],
                "camera_height": cam.height}
        return g, info

    def pick(self, m, check_walls, on_object=False, k=1, sep=0, max_checks=150):
        """Up to k grasps in descending quality, at least sep px apart; with check_walls, only wall-feasible ones
        (rejected pixels suppress a 4 px disc). Returns picks [(i, j, min wall distance)] and the checks used."""
        s = m["q"].copy()
        if on_object:
            s = np.where(m["z"] < m["floor_d"] - OBJ_ABOVE, s, -np.inf)
        rr, cc = np.indices(s.shape)
        picks, checks = [], 0
        while len(picks) < k and np.isfinite(s.max()):
            i, j = np.unravel_index(int(np.argmax(s)), s.shape)
            dwall = None
            if check_walls:
                if checks >= max_checks:
                    break
                checks += 1
                ok, dwall = self.feasible(self.target(m, i, j)[0])
                if not ok:
                    s[(rr - i) ** 2 + (cc - j) ** 2 <= 16] = -np.inf
                    continue
            picks.append((int(i), int(j), dwall))
            s[(rr - i) ** 2 + (cc - j) ** 2 <= max(sep, 0) ** 2] = -np.inf
        return picks, checks

    def grasp(self, depth, variant):
        m = self.maps(depth, centred=variant in ("b", "d", "e"), cam=self.cam_e if variant == "e" else self.cam)
        extra = {}
        if variant in ("c", "d", "e"):
            picks, checks = self.pick(m, True)
            extra.update(wall_checks=checks, no_feasible=not picks)
            if picks:
                i, j, dw = picks[0]
                extra["wall_dist_mm"] = 1000 * dw
            else:
                i, j = np.unravel_index(int(np.argmax(m["q"])), m["q"].shape)
        else:
            i, j = np.unravel_index(int(np.argmax(m["q"])), m["q"].shape)
        g, info = self.target(m, i, j)
        if variant in ("a", "b"):
            extra["wall_ok_unchecked"], extra["wall_dist_mm"] = (lambda r: (bool(r[0]), 1000 * r[1]))(self.feasible(g))
        info.update(extra)
        return g, info

    def candidates(self, depth, variant, k=10, seps=(12, 8, 5)):
        m = self.maps(depth, centred=variant in ("b", "d", "e"), cam=self.cam_e if variant == "e" else self.cam)
        picks, used, checks = [], None, 0
        for sep in seps:
            picks, checks = self.pick(m, variant in ("c", "d", "e"), on_object=True, k=k, sep=sep, max_checks=400)
            used = sep
            if len(picks) >= k:
                break
        return m, picks, used, checks


# ------------------------------------------------------------------ trials

def run_trial(w, g):
    with contextlib.redirect_stdout(io.StringIO()):
        res, _ = w.attempt(g, save_state=False)
    return res


def emit_factory(path):
    f = open(path, "a")

    def emit(row):
        row["utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        f.write(json.dumps(row, default=float) + "\n")
        f.flush()
    return emit


def child_row(w, per, base, variant, nseed, g_info=None, d_xy=(0.0, 0.0), d_yaw=0.0):
    def go():
        row = dict(base)
        if variant == "a":
            with contextlib.redirect_stdout(io.StringIO()):
                g, info = w.make_grasp("H", nseed, [])
        elif variant == "cand":
            m, i, j = g_info
            g, info = per.target(m, i, j, d_xy, d_yaw)
            info["wall_ok_after_change"], dw = per.feasible(g)
            info["wall_dist_mm"] = 1000 * dw
        else:
            g, info = per.grasp(per.depth_e(nseed) if variant == "e" else w.sensed_depth(nseed), variant)
        row.update(info)
        row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], yaw_deg=float(np.degrees(g.yaw)), tip_z=g.tip_z, opening_m=g.opening_m)
        row.update(run_trial(w, g))
        return row
    st, out = PT.in_child(go)
    if st != "ok":
        out = dict(base, outcome="error", error=str(out))
    return out


def stage_fix(a, rows):
    path = os.path.join(a.out, "fix_trials.jsonl")
    done = set()
    if a.resume and os.path.exists(path):
        for ln in open(path):
            r = json.loads(ln)
            if r["variant"] in ("a", "b", "c", "d") and r["outcome"] != "error":
                done.add((r["object"], r["ps"], r["first"], r["variant"], r["rep"]))
    near, away = pick_states(rows)
    order = near + away
    rng = np.random.default_rng(21)
    order = [order[i] for i in rng.permutation(len(order))]
    check = set([id(x) for x in near[:10]] + [id(x) for x in away[:10]])
    emit = emit_factory(path)
    PT.nets()
    n = 0
    for k, s in enumerate(order):
        if a.limit and n >= a.limit:
            break
        reps = 2 if s["near"] else 1
        plan = [(v, r) for v in ("b", "c", "d") for r in range(reps)]
        if id(s) in check:
            plan = [("a", 0)] + plan
        plan = [(v, r) for v, r in plan if (s["object"], s["ps"], s["first"], v, r) not in done]
        if not plan:
            continue
        pace()
        step = {"opt": s["first"], "nseed": s["nseed"], "centres": [],
                "expect": {"outcome": s["outcome"], "final_pose": s["final_pose"]}}
        base = {k2: s[k2] for k2 in ("object", "obj_index", "ps", "first", "d_mm", "near")}
        base["state_rep"] = s["rep"]
        try:
            w = PT.replay_world([s["object"]], s["ps"], [step])
        except Exception as e:  # noqa: BLE001
            emit(dict(base, variant="replay", outcome="error", error=repr(e)[:300]))
            n += 1
            continue
        n += 1
        emit(dict(base, variant="replay", outcome="ok", resumed=bool(done)))
        per = Perceiver(w)
        if k == 0:
            json.dump(per.footprint(), open(os.path.join(a.out, "footprint.json"), "w"), indent=1)
        node = 2 + 9 * (0 if s["first"] == "H" else 1)
        for v, r in plan:
            pace()
            nseed = PT.noise_seed("pilot", s["obj_index"], s["ps"], node, r)
            emit(child_row(w, per, dict(base, variant=v, rep=r, noise_seed=nseed), v, nseed))
            n += 1
        per.close()
        w.close()
    return n


def stage_fixe(a, rows):
    """Fix e on the same states as stage fix, same order, same noise seeds."""
    near, away = pick_states(rows)
    order = near + away
    rng = np.random.default_rng(21)
    order = [order[i] for i in rng.permutation(len(order))]
    emit = emit_factory(os.path.join(a.out, "fixe_trials.jsonl"))
    PT.nets()
    n = 0
    for s in order:
        pace()
        step = {"opt": s["first"], "nseed": s["nseed"], "centres": [],
                "expect": {"outcome": s["outcome"], "final_pose": s["final_pose"]}}
        base = {k2: s[k2] for k2 in ("object", "obj_index", "ps", "first", "d_mm", "near")}
        base["state_rep"] = s["rep"]
        try:
            w = PT.replay_world([s["object"]], s["ps"], [step])
        except Exception as e:  # noqa: BLE001
            emit(dict(base, variant="replay", outcome="error", error=repr(e)[:300]))
            n += 1
            continue
        n += 1
        per = Perceiver(w)
        emit(dict(base, variant="replay", outcome="ok", camera_height_e=H_E, robot_seen_e=per.view_e_clear()))
        node = 2 + 9 * (0 if s["first"] == "H" else 1)
        for r in range(2 if s["near"] else 1):
            pace()
            nseed = PT.noise_seed("pilot", s["obj_index"], s["ps"], node, r)
            emit(child_row(w, per, dict(base, variant="e", rep=r, noise_seed=nseed), "e", nseed))
            n += 1
        per.close()
        w.close()
    return n


def stage_first(a, rows):
    emit = emit_factory(os.path.join(a.out, "first_trials.jsonl"))
    PT.nets()
    n = 0
    for o, oi, ps in scenes_100(rows):
        pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Perceiver(w)
        seen = per.view_e_clear()
        for v in a.variants:
            for r in (0, 1):
                pace()
                nseed = PT.noise_seed("pilot", oi, ps, 0, r)
                emit(child_row(w, per, {"object": o, "obj_index": oi, "ps": ps, "variant": v, "rep": r, "noise_seed": nseed,
                                        "robot_seen_e": seen}, v, nseed))
                n += 1
        per.close()
        w.close()
    return n


def stage_cands(a, rows):
    emit = emit_factory(os.path.join(a.out, "cand_trials.jsonl"))
    PT.nets()
    n = 0
    for o, oi, ps in scenes_100(rows):
        pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Perceiver(w)
        nseed = PT.noise_seed("pilot", oi, ps, 0, 0)
        m, picks, sep, checks = per.candidates(per.depth_e(nseed) if a.variant == "e" else w.sensed_depth(nseed), a.variant)
        for ci, (i, j, _) in enumerate(picks):
            for run in (0, 1):
                pace()
                rng = np.random.default_rng([oi, ps, ci, run, 77])
                rad, th = 0.003 * np.sqrt(rng.uniform()), rng.uniform(0, 2 * np.pi)
                d_xy = (rad * np.cos(th), rad * np.sin(th))
                d_yaw = float(np.radians(rng.uniform(-5, 5)))
                base = {"object": o, "obj_index": oi, "ps": ps, "variant": a.variant, "cand": ci, "run": run,
                        "rank_quality": float(m["q"][i, j]), "n_cands": len(picks), "sep_px": sep, "wall_checks": checks, "noise_seed": nseed,
                        "d_xy_mm": [1000 * d_xy[0], 1000 * d_xy[1]], "d_yaw_deg": float(np.degrees(d_yaw))}
                emit(child_row(w, per, base, "cand", nseed, g_info=(m, i, j), d_xy=d_xy, d_yaw=d_yaw))
                n += 1
        per.close()
        w.close()
    return n


def stage_confirm(a, rows):
    """Owner's replaced go/no-go (2026-12-24 17:53 IST, docs/phase2/crop_wall_checks_plan.md): the step-3 runs only
    choose a grasp. Picker's choice = most successes of 2 (ties: the network's ranking); baseline = the top-ranked
    grasp. Both run 4 more times with new small changes, the same change for both in each run; if they are the same
    grasp it runs once per change and the result counts for both."""
    cand = [json.loads(ln) for ln in open(os.path.join(a.out, "cand_trials.jsonl"))]
    by = {}
    for r in cand:
        by.setdefault((r["object"], r["ps"]), []).append(r)
    emit = emit_factory(os.path.join(a.out, "confirm_trials.jsonl"))
    PT.nets()
    n = 0
    for o, oi, ps in scenes_100(rows):
        rs = by.get((o, ps), [])
        if not rs:
            continue
        variant = rs[0]["variant"]
        succ = {}
        for r in rs:
            succ.setdefault(r["cand"], []).append(r["outcome"] == "success")
        pick = sorted(succ, key=lambda c: (-sum(succ[c]), c))[0]
        pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Perceiver(w)
        nseed = PT.noise_seed("pilot", oi, ps, 0, 0)
        m, picks, _, _ = per.candidates(per.depth_e(nseed) if variant == "e" else w.sensed_depth(nseed), variant)
        rec = {r["cand"]: (r["pixel_row"], r["pixel_col"]) for r in rs}
        same_cands = all(abs(m["rows"][i, j] - rec[c][0]) < 1e-9 and abs(m["cols"][i, j] - rec[c][1]) < 1e-9
                         for c, (i, j, _) in enumerate(picks) if c in rec)
        roles = [("baseline", 0)] + ([] if pick == 0 else [("picker", pick)])
        for run in range(4):
            rng = np.random.default_rng([oi, ps, run, 99])
            rad, th = 0.003 * np.sqrt(rng.uniform()), rng.uniform(0, 2 * np.pi)
            d_xy = (rad * np.cos(th), rad * np.sin(th))
            d_yaw = float(np.radians(rng.uniform(-5, 5)))
            for role, c in roles:
                pace()
                i, j, _ = picks[c]
                base = {"object": o, "obj_index": oi, "ps": ps, "variant": variant, "role": role, "cand": c, "pick": pick,
                        "same_grasp": pick == 0, "run": run, "first_runs_successes": {str(k): sum(v) for k, v in succ.items()},
                        "candidates_reproduced": same_cands, "noise_seed": nseed,
                        "d_xy_mm": [1000 * d_xy[0], 1000 * d_xy[1]], "d_yaw_deg": float(np.degrees(d_yaw))}
                emit(child_row(w, per, base, "cand", nseed, g_info=(m, i, j), d_xy=d_xy, d_yaw=d_yaw))
                n += 1
        per.close()
        w.close()
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("fix", "fixe", "first", "cands", "confirm"), required=True)
    ap.add_argument("--trials", default="results/q3-pilot/trials")
    ap.add_argument("--out", default="results/q8-crop-wall")
    ap.add_argument("--variant", default="d", help="cands: the variant whose map gives the candidates")
    ap.add_argument("--variants", nargs="+", default=["d", "e"], help="first: variants to run")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many trials (smoke test)")
    ap.add_argument("--resume", action="store_true", help="fix: skip trials already in fix_trials.jsonl")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = pilot_rows(a.trials)
    t0 = time.time()
    n = {"fix": stage_fix, "fixe": stage_fixe, "first": stage_first, "cands": stage_cands, "confirm": stage_confirm}[a.stage](a, rows)
    print(json.dumps({"stage": a.stage, "trials": n, "hours": (time.time() - t0) / 3600}), flush=True)


if __name__ == "__main__":
    main()
