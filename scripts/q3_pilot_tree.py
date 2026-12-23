"""Q3: Phase 2 Step 3 pilot trials (pre-registration v0.4, docs/phase2/preregistration.md).

Stages (run in the pre-registered order, one process, single-threaded):
  restore-check  seeds 1800-1809 on the 6 YCB objects (§3 item 2); results are
                 readable (test scenes, excluded from all results)
  screen         EGAD screening on seeds 1900-1909: oracle band search only,
                 no grasp executed (§4.1); readable
  clutter-gate   clutter settling check on seeds 3000-3029 (§4.5); readable
  tree           single-object attempt tree, 48 objects x seeds 2000-2009 (§4.3)
  clutter-tree   clutter attempt tree on seeds 3000-3029 (§4.5)

Blinding (owner, 2026-12-22): the tree stages write every trial row to disk
and print nothing about outcomes. Progress output and STATUS.md show only
trials completed, errors, temperature and time.

Cell and networks are Phase 1 P1-2 final (sim/grasp_trial.py, camera 0.40 m,
GG-CNN2 on the 300x300 frame, GR-ConvNet on the central 224 crop). Changes for
the pilot (§3): abort at the end of LIFT if the object did not rise;
post-failure states reached by os.fork() (Addendum 5; replay is the approved
fallback, pybullet.restoreState failed its check, Addendum 2); failed-grasp
masks; measured durations and arm-moving time; object movement after each
failure. Addendum 5 also adds, on each initial scene, O (GR-ConvNet on
JPEG-20 depth, H's noise seeds, node 52) and the hand-placed grasp (node 53).

Usage:
  python -m scripts.q3_pilot_tree --stage restore-check --out results/q3-pilot
  python -m scripts.q3_pilot_tree --stage tree --out results/q3-pilot
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import io
import json
import math
import os
import subprocess
import time

import numpy as np
import pybullet as p

from sim.agv import AGVConfig, Waypoint
from sim.arm import ArmConfig
from sim.grasp import GraspConfig, GraspCycle, GraspState, GraspTarget
from sim.grasp_perception import CROP_OFFSET, OverheadCamera, network_input, predict, to_world
from sim.grasp_trial import Trial, TrialConfig, object_extent_m, object_spec
from sim.gripper import GRIPPER_MAX_OPENING, GripperConfig
from sim.robot import Robot, RobotConfig
from sim.scene import Scene, SceneConfig
from sim.world import World, WorldConfig

YCB6 = ("YcbBanana", "YcbFoamBrick", "YcbGelatinBox", "YcbMediumClamp", "YcbScissors", "YcbStrawberry")
CAMERA_HEIGHT = 0.40
R0, R1, R2, RSENS = 4, 4, 2, 2
A2_OPTS = ("H", "L", "Hm20", "Lm20")          # attempt-2 and attempt-3 options
SENS_OPTS = ("Hm10", "Lm10", "Hm30", "Lm30")  # radius sensitivity, attempt 2 only
# Addendum 5 (owner, 2026-12-23): new nodes after the pre-registered 0-51, so no existing noise seed changes.
O_NODE = 52        # O = GR-ConvNet on JPEG-20 depth, first attempt, R0 seeds = H's first-attempt noise seeds
ORACLE0_NODE = 53  # hand-placed grasp once on the initial scene
O_CODEC = "jpeg20"
PILOT_SEEDS = tuple(range(2000, 2010))
CHECK_SEEDS = tuple(range(1800, 1810))
SCREEN_SEEDS = tuple(range(1900, 1910))
CLUTTER_SEEDS = tuple(range(3000, 3030))
SEED_OFFSET = {"pilot": 0, "check": 500_000_000, "clutter": 600_000_000, "dev": 700_000_000}
MOVED_MM, MOVED_DEG = 5.0, 5.0
SETTLE_S, RETRACT_TIMEOUT_S = 2.0, 15.0
MODEL = {"H": "grconvnet", "L": "ggcnn2"}
_NETS: dict = {}


# ---------------------------------------------------------------- helpers

def nets():
    if not _NETS:
        import cv2
        import torch
        torch.set_num_threads(1)
        cv2.setNumThreads(1)       # no thread pools to carry across os.fork (and single-threaded anyway)
        from sim.grasp_nets import load_ggcnn2, load_grconvnet
        _NETS["ggcnn2"] = load_ggcnn2()
        _NETS["grconvnet"] = load_grconvnet()
    return _NETS


def parse_option(opt: str):
    """'H' / 'L' / 'Hm20' / 'oracle' / 'O' -> (model key, mask radius m or None)."""
    if opt in ("oracle", "O"):
        return opt, None
    return opt[0], (float(opt[2:]) / 1000.0 if "m" in opt[1:] else None)


def noise_seed(kind: str, obj_index: int, placement_seed: int, node: int, r: int) -> int:
    """Pre-registered formula: 1e6*object + 1e4*(placement seed mod 100) + 100*node + r (+ stage offset)."""
    return SEED_OFFSET[kind] + 1_000_000 * obj_index + 10_000 * (placement_seed % 100) + 100 * node + r


def quat_angle_deg(q0, q1) -> float:
    d = abs(float(np.dot(q0, q1)))
    return math.degrees(2.0 * math.acos(min(1.0, d)))


def tctl() -> float | None:
    import glob
    for n in glob.glob("/sys/class/hwmon/hwmon*/name"):
        if open(n).read().strip() == "k10temp":
            return int(open(os.path.join(os.path.dirname(n), "temp1_input")).read()) / 1000
    return None


def cool_down(hi=75.0, lo=70.0, poll=15.0, pause_file=None) -> float:
    """Pause only past 75 C (owner's rule), resume below 70 C; also wait on AC power and a PAUSE file."""
    waited = 0.0
    t = tctl()
    if t is not None and t >= hi:
        while (tctl() or 0) >= lo:
            time.sleep(poll)
            waited += poll
    ac = "/sys/class/power_supply/AC/online"
    while (os.path.exists(ac) and open(ac).read().strip() != "1") or (pause_file and os.path.exists(pause_file)):
        time.sleep(poll)
        waited += poll
    return waited


# ---------------------------------------------------------------- grasp cycle

class PilotCycle(GraspCycle):
    """GraspCycle with an abort at the end of LIFT when no object rose (§3 item 1),
    state-entry times for the duration measurement, and, in clutter, 'any object'
    semantics for the lift check and delivery."""

    def __init__(self, *a, any_object: bool = False, **k):
        super().__init__(*a, **k)
        self.any_object = any_object
        self.aborted = False
        self.entries: list[tuple[str, float]] = []

    def _object_lifted(self, min_rise_m: float = 0.05) -> bool:
        ids = self.scene.object_ids if self.any_object else [self._target_object_id]
        z0 = self.scene.cfg.bin_a.wall_thickness + min_rise_m
        return any(p.getBasePositionAndOrientation(i, physicsClientId=self.world.client_id)[0][2] > z0 for i in ids)

    def _enter_state(self, new_state, now):
        if self.state == GraspState.LIFT and new_state == GraspState.TRANSIT and not self._object_lifted():
            self._lifted = False
            self.aborted = True
            self.entries.append(("abort", now))
            self.state = GraspState.FAILED
            self._state_entry_time = now
            self.timeout_state = "abort_not_lifted"
            return
        self.entries.append((new_state.value, now))
        super()._enter_state(new_state, now)

    def t_of(self, state: str):
        for s, t in self.entries:
            if s == state:
                return t
        return None


# ---------------------------------------------------------------- world

class PilotWorld(Trial):
    """Trial (Phase 1 P1-2 cell) for one or more objects, with save/restore of the
    full state and an attempt runner. For one object, __init__ follows
    Trial.__init__ line by line."""

    def __init__(self, objs, placement_seed: int, cfg: TrialConfig | None = None):
        self.cfg = cfg or TrialConfig(camera_height=CAMERA_HEIGHT)
        self.objs = list(objs)
        self.obj = self.objs[0] if len(self.objs) == 1 else "+".join(self.objs)
        self.world = World(WorldConfig(gui=False, realtime=False))
        self.world.reset()
        # Restore determinism: without this, Bullet's overlapping-pair order depends on
        # the run's history, so restoring a saved state does not reproduce a run once the
        # world has moved on (found by the restore check, 2026-12-22). Solver ordering
        # only; no physical parameter changes.
        p.setPhysicsEngineParameter(deterministicOverlappingPairs=1, physicsClientId=self.world.client_id)
        margin = min(max(object_extent_m(o) for o in self.objs) / 2 + self.cfg.wall_clearance_m, 0.13)
        sc = SceneConfig(objects=tuple(object_spec(o) for o in self.objs), placement_seed=placement_seed,
                         spawn_margin=margin)
        px = self.cfg.park_x
        gcfg = GripperConfig(drive="constraint", finger_max_force=self.cfg.finger_force_n,
                             finger_lateral_friction=self.cfg.finger_friction)
        self.robot = Robot(self.world, RobotConfig(
            agv=AGVConfig(cruise_speed=0.5, max_yaw_rate_rps=self.cfg.agv_yaw_rate_rps, waypoints=(
                Waypoint(xy=(px, 0.0), dwell_s=1e9, face_xy=sc.bin_a.center_xy),
                Waypoint(xy=(-px, 0.0), dwell_s=1e9, face_xy=sc.bin_b.center_xy))),
            arm=ArmConfig(with_gripper=True, gripper=gcfg, control_hz=self.cfg.robot_hz),
            arm_mount_offset=(self.cfg.arm_mount_forward_m, 0.0, 0.0)))
        self.robot.reset()
        self.scene = Scene(self.world, sc)
        self.scene.reset()
        self.object_ids = list(self.scene.object_ids)
        self.object_id = self.object_ids[0]
        if self.cfg.object_friction is not None:
            for oid in self.object_ids:
                p.changeDynamics(oid, -1, lateralFriction=self.cfg.object_friction, physicsClientId=self.world.client_id)
        self.world.register_callback(rate_hz=self.cfg.robot_hz, fn=self.robot.step_callback)
        self.camera = OverheadCamera(sc.bin_a.center_xy, height=self.cfg.camera_height)
        self._clear_camera_view()
        self.world.run_for(self.cfg.settle_s)
        self._check_view_clear()
        # pilot additions: one dispatcher for the active cycle, one arm-motion monitor
        self.active: PilotCycle | None = None
        self.measuring = False
        self.moving_s = 0.0
        self._mon_q = self.robot.arm.get_joint_positions().copy()
        self._mon_t = self.world.sim_time
        self.world.register_callback(30.0, self._dispatch)
        self.world.register_callback(30.0, self._monitor)

    # -- callbacks
    def _dispatch(self, t):
        if self.active is not None:
            self.active.tick(t)

    def _monitor(self, t):
        q = self.robot.arm.get_joint_positions()
        dt_ = t - self._mon_t
        if self.measuring and dt_ > 0 and float(np.max(np.abs(q - self._mon_q))) / dt_ > 1e-3:
            self.moving_s += dt_
        self._mon_q, self._mon_t = q.copy(), t

    # -- state
    def snapshot(self):
        agv, arm, grip = self.robot.agv, self.robot.arm, self.robot.arm.gripper
        sid = p.saveState(physicsClientId=self.world.client_id)
        ctl = {"step": self.world._step_count, "next": [cb._next_step for cb in self.world._callbacks],
               "agv": (agv._current_wp, agv._dwell_remaining, agv._last_step_time, agv._pending_face_yaw),
               "arm_target": arm._target_q.copy(), "grip": grip._target_opening,
               "mon": (self._mon_q.copy(), self._mon_t)}
        return sid, ctl

    def restore(self, snap):
        sid, ctl = snap
        agv, arm, grip = self.robot.agv, self.robot.arm, self.robot.arm.gripper
        p.restoreState(stateId=sid, physicsClientId=self.world.client_id)
        self.world._step_count = ctl["step"]
        for cb, n in zip(self.world._callbacks, ctl["next"]):
            cb._next_step = n
        agv._current_wp, agv._dwell_remaining, agv._last_step_time, agv._pending_face_yaw = ctl["agv"]
        arm._target_q = ctl["arm_target"].copy()
        grip._target_opening = ctl["grip"]
        grip._apply_target()
        grip.follow_arm_ee()
        self._mon_q, self._mon_t = ctl["mon"][0].copy(), ctl["mon"][1]
        self.active, self.measuring, self.moving_s = None, False, 0.0

    def drop(self, snap):
        p.removeState(snap[0], physicsClientId=self.world.client_id)

    def controller_state(self) -> dict:
        """Arm, finger and gripper-constraint state (restore check (iii))."""
        cid = self.world.client_id
        arm, grip = self.robot.arm, self.robot.arm.gripper
        fingers = [p.getJointState(grip.body_id, j, physicsClientId=cid)[0] for j in grip.finger_joint_indices]
        ci = p.getConstraintInfo(grip._drive_cid, physicsClientId=cid)
        gb = p.getBasePositionAndOrientation(grip.body_id, physicsClientId=cid)
        return {"arm_q": arm.get_joint_positions().tolist(), "fingers": fingers, "grip_target": grip._target_opening,
                "constraint_pivot": list(ci[7]), "constraint_orn": list(ci[9]),
                "gripper_base": list(gb[0]) + list(gb[1])}

    # -- geometry
    def poses(self):
        cid = self.world.client_id
        return {oid: p.getBasePositionAndOrientation(oid, physicsClientId=cid) for oid in self.object_ids}

    def _in_bin(self, pos, b) -> bool:
        cx, cy = b.center_xy
        L, W, H = b.inner_size
        return abs(pos[0] - cx) < L / 2 and abs(pos[1] - cy) < W / 2 and pos[2] < H + 0.10

    def in_bin_a(self, oid) -> bool:
        return self._in_bin(self.poses()[oid][0], self.scene.cfg.bin_a)

    def in_bin_b(self, oid) -> bool:
        return self._in_bin(self.poses()[oid][0], self.scene.cfg.bin_b)

    def topmost_object(self) -> int:
        ps = self.poses()
        inside = [o for o in self.object_ids if self._in_bin(ps[o][0], self.scene.cfg.bin_a)]
        return max(inside or self.object_ids, key=lambda o: ps[o][0][2])

    # -- grasps
    def network_grasp_masked(self, key: str, depth_m: np.ndarray, centres_px, radius_m, codec: str | None = None):
        """As Trial.network_grasp (no fit), with pixels near earlier failed grasp centres excluded
        from the argmax (§3 item 3). codec: the offload path O (Addendum 5); as in Phase 1, the
        network and the grasp pose both use the decoded depth. codec None leaves depth_m untouched."""
        from sim.depth_codec import roundtrip
        model = MODEL[key]
        raw = depth_m
        depth_m, nbytes = roundtrip(depth_m, codec)
        info_mask = {"mask_radius_mm": None if radius_m is None else radius_m * 1000, "mask_dropped": False,
                     "mask_centres_px": centres_px if radius_m is not None else []}
        width_ok = None
        if radius_m is not None and centres_px:
            r_px = radius_m * self.camera.focal_px / (self.cfg.camera_height - self.scene.cfg.bin_a.wall_thickness)
            cen = np.asarray(centres_px, float)

            def width_ok(w_px, rows, cols):
                ok = np.ones(np.shape(rows), bool)
                for r0, c0 in cen:
                    ok &= (rows - r0) ** 2 + (cols - c0) ** 2 > r_px ** 2
                if not ok.any():
                    info_mask["mask_dropped"] = True
                return ok
        crop = CROP_OFFSET if model == "grconvnet" else None
        mode = "crop" if model == "grconvnet" else "resize"
        pg, _ = predict(nets()[model], network_input(depth_m, model, mode), crop_offset=crop, width_ok=width_ok)
        wg = to_world(pg, depth_m, self.camera)
        opening = float(np.clip(wg.width_m + self.cfg.width_margin_m, 0.01, 2 * GRIPPER_MAX_OPENING))
        g = GraspTarget(xy=(float(wg.position[0]), float(wg.position[1])), yaw=wg.yaw,
                        tip_z=self.tip_z(float(wg.position[2])), opening_m=opening)
        info = {"quality": pg.quality, "angle_rad": pg.angle, "width_px": pg.width_px, "width_m": wg.width_m,
                "pixel_row": pg.row, "pixel_col": pg.col, "surface_z": float(wg.position[2]), "infer_s": pg.infer_s}
        if codec is not None:
            info.update(codec=codec, encoded_bytes=nbytes, depth_err_mm=float(np.abs(depth_m - raw).mean() * 1000.0))
        info.update(info_mask)
        return g, info

    def make_grasp(self, opt: str, nseed: int, centres_px):
        key, radius = parse_option(opt)
        if key == "oracle":
            if len(self.object_ids) > 1:
                self.object_id = self.topmost_object()
            g = self.oracle_grasp()
            return g, {"oracle_band_width_m": self.oracle_band_width_m}
        depth = self.sensed_depth(nseed)
        if key == "O":
            return self.network_grasp_masked("H", depth, [], None, codec=O_CODEC)
        return self.network_grasp_masked(key, depth, centres_px, radius)

    # -- attempt
    def _retract(self):
        """Open, move the arm to the camera-clear pose, wait until it arrives."""
        self.robot.arm.gripper.open()
        self._clear_camera_view_target()
        t_end = self.world.sim_time + RETRACT_TIMEOUT_S
        arm = self.robot.arm
        self.world.run_for(RETRACT_TIMEOUT_S, should_stop=lambda: (
            float(np.max(np.abs(arm.get_joint_positions() - arm._target_q))) < 0.02 or self.world.sim_time >= t_end))

    def _clear_camera_view_target(self):
        tip = np.array([self.cfg.park_x + self.cfg.arm_mount_forward_m + 0.15, 0.0, 0.35])
        cyc = GraspCycle(self.world, self.robot, self.scene, GraspConfig(hold_mode="friction"))
        q, _ = cyc.solve_tip_ik(tip, yaw=0.0)
        self.robot.arm.set_joint_positions(q)

    def attempt(self, grasp: GraspTarget, save_state: bool = True) -> dict:
        """Run one attempt from the current state; classify; settle; optionally save the post-failure state."""
        before = self.poses()
        clutter = len(self.object_ids) > 1
        if clutter:
            ps = before
            target = min(self.object_ids, key=lambda o: (ps[o][0][0] - grasp.xy[0]) ** 2 + (ps[o][0][1] - grasp.xy[1]) ** 2)
        else:
            target = self.object_id
        cyc = PilotCycle(self.world, self.robot, self.scene, GraspConfig(hold_mode="friction"), any_object=clutter)
        self.active, self.moving_s, self.measuring = cyc, 0.0, True
        t0 = self.world.sim_time
        cyc.start(target, grasp=grasp)
        self.world.run_for(self.cfg.timeout_s, should_stop=cyc.is_done)
        self.active = None
        delivered = [o for o in self.object_ids if self.in_bin_b(o)]
        transit = 0.0
        if cyc.t_of("transit") is not None and cyc.t_of("approach_drop") is not None:
            transit += cyc.t_of("approach_drop") - cyc.t_of("transit")
        if cyc.t_of("return_home") is not None and cyc.t_of("done") is not None:
            transit += cyc.t_of("done") - cyc.t_of("return_home")
        row = {"final_state": cyc.state.value, "timeout_state": cyc.timeout_state, "lifted": bool(cyc.lifted)}
        if cyc.state == GraspState.DONE and delivered:
            row["outcome"] = "success"
            t_end = cyc.t_of("return_home")
            row["duration_s"] = (t_end - t0) - (cyc.t_of("approach_drop") - cyc.t_of("transit"))
            self.measuring = False
            row["moving_s"] = self.moving_s
            row["state_saved"] = False
            return row, None
        # a failure: abort-at-lift, drop, timeout
        self._retract()
        t_end = self.world.sim_time
        self.measuring = False
        row["duration_s"] = (t_end - t0) - transit
        row["moving_s"] = self.moving_s
        self.world.run_for(SETTLE_S)
        after = self.poses()
        lost = [o for o in self.object_ids if not self.in_bin_a(o)]
        if cyc.aborted:
            row["outcome"] = "not_lifted"
        elif cyc.state == GraspState.DONE:
            row["outcome"] = "dropped_in_bin_a" if not lost else "lost"
        else:
            row["outcome"] = "timeout" if not lost else "lost"
        o = target
        row["move_mm"] = 1000.0 * float(np.linalg.norm(np.subtract(after[o][0], before[o][0])))
        row["rot_deg"] = quat_angle_deg(before[o][1], after[o][1])
        row["moved"] = bool(row["move_mm"] > MOVED_MM or row["rot_deg"] > MOVED_DEG)
        row["final_pose"] = list(after[o][0]) + list(after[o][1])
        row["retriable"] = not lost
        snap = None
        if not lost and save_state:
            snap = self.snapshot()
        row["state_saved"] = snap is not None
        return row, snap


# ---------------------------------------------------------------- restore methods

# "fork" (owner's decision, Addendum 5): every trial runs in an os.fork() copy of the process that holds
# the state it starts from; the parent waits, so one process works at a time. Adapted from the owner's
# fork_scene_tree.py. "replay" (approved fallback): every trial builds a fresh world and re-runs the
# attempts that led to its post-failure state; each replayed attempt must reproduce its recorded outcome
# and final object pose (0.1 mm, 0.1 deg) or the trial is an error row. "state": pybullet
# saveState/restoreState, failed its check (Addendum 2); kept only for the record.
RESTORE = "fork"
CAPTURE_START = False   # restore check only: record the controller state and object poses at each trial's start


def start_state(w) -> dict:
    return {"ctl": w.controller_state(), "poses": [list(a) + list(b) for a, b in (w.poses()[o] for o in w.object_ids)]}


class ReplayMismatch(RuntimeError):
    pass


def replay_world(objs, ps: int, steps):
    """Fresh world, then the recorded attempts re-run in order. Returns the world in the post-failure state."""
    with contextlib.redirect_stdout(io.StringIO()):
        w = PilotWorld(objs, ps)
        for st in steps:
            g, _ = w.make_grasp(st["opt"], st["nseed"], st["centres"])
            r, _ = w.attempt(g, save_state=False)
            c = _close(st["expect"], r)
            if not c["ok"]:
                w.close()
                raise ReplayMismatch(f"replay of {st['opt']} (noise seed {st['nseed']}) did not reproduce: {c}")
    return w


def _step(opt, nseed, centres, res):
    return {"opt": opt, "nseed": nseed, "centres": [list(c) for c in centres],
            "expect": {"outcome": res["outcome"], "final_pose": res.get("final_pose")}}


# ---------------------------------------------------------------- scene tree

def run_scene_tree(kind: str, objs, obj_index: int, ps: int, emit) -> int:
    """Pre-registered tree (§4.3) for one scene. emit(row) writes one trial row.
    Returns the number of trials run."""
    if RESTORE == "fork":
        return run_scene_tree_fork(kind, objs, obj_index, ps, emit)
    n = 0
    replay = RESTORE == "replay"
    w = None
    if replay:
        s0 = []
        name = objs[0] if len(objs) == 1 else "+".join(objs)
    else:
        with contextlib.redirect_stdout(io.StringIO()):
            w = PilotWorld(objs, ps)
        s0 = w.snapshot()
        name = w.obj
    base = {"kind": kind, "object": name, "obj_index": obj_index, "placement_seed": ps, "restore": RESTORE}

    def one(node, opt, r, snap, centres, history, nseed=None):
        nonlocal n
        cool_down(pause_file=PAUSE)
        nseed = noise_seed(kind, obj_index, ps, node, r) if nseed is None else nseed
        row = dict(base, node=node, option=opt, rep=r, noise_seed=nseed, history=history)
        ww = None
        try:
            if replay:
                ww = replay_world(objs, ps, snap)
            else:
                w.restore(snap)
                ww = w
            if CAPTURE_START:
                row["start"] = start_state(ww)
            with contextlib.redirect_stdout(io.StringIO()):
                g, info = ww.make_grasp(opt, nseed, centres)
                res, new = ww.attempt(g, save_state=not replay)
            if replay:
                new = snap + [_step(opt, nseed, centres, res)] if res.get("retriable") else None
                res["state_saved"] = new is not None
            row.update(info)
            row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], yaw_deg=float(np.degrees(g.yaw)), tip_z=g.tip_z,
                       opening_m=g.opening_m)
            row.update(res)
        except Exception as e:  # noqa: BLE001 - recorded as an error row
            row.update(outcome="error", error=repr(e)[:300], state_saved=False)
            new = None
        finally:
            if replay and ww is not None:
                ww.close()
        row["utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        emit(row)
        n += 1
        return row, new

    def drop(new):
        if not replay and new is not None:
            w.drop(new)

    # attempt 1: H and L, R0 seeds each, from the initial state
    s1 = {}
    for mi, m in enumerate(("H", "L")):
        for r in range(R0):
            row, new = one(mi, m, r, s0, [], [])
            if new is not None:
                if m not in s1:
                    s1[m] = (new, [row.get("pixel_row"), row.get("pixel_col")])
                else:
                    drop(new)
    # Addendum 5: O (GR-ConvNet on JPEG-20 depth) with H's first-attempt noise seeds; hand-placed grasp once
    for r in range(R0):
        _, new = one(O_NODE, "O", r, s0, [], [], noise_seed(kind, obj_index, ps, 0, r))
        drop(new)
    _, new = one(ORACLE0_NODE, "oracle", 0, s0, [], [])
    drop(new)
    # attempt 2 from each first-failure state; sensitivity masks; oracle
    s2 = {}
    for mi, m in enumerate(("H", "L")):
        if m not in s1:
            continue
        snap, c1 = s1[m]
        base_node = 2 + 9 * mi
        for oi, opt in enumerate(A2_OPTS):
            for r in range(R1):
                row, new = one(base_node + oi, opt, r, snap, [c1], [m])
                if new is not None:
                    if (m, opt) not in s2:
                        s2[(m, opt)] = (new, [c1, [row.get("pixel_row"), row.get("pixel_col")]])
                    else:
                        drop(new)
        for oi, opt in enumerate(SENS_OPTS):
            for r in range(RSENS):
                _, new = one(base_node + 4 + oi, opt, r, snap, [c1], [m])
                drop(new)
        _, new = one(base_node + 8, "oracle", 0, snap, [], [m])
        drop(new)
    # attempt 3 from each first-failure state of an attempt-2 option
    for mi, m in enumerate(("H", "L")):
        for oi, o2 in enumerate(A2_OPTS):
            if (m, o2) not in s2:
                continue
            snap, cents = s2[(m, o2)]
            node0 = 20 + 4 * (4 * mi + oi)
            for oj, opt in enumerate(A2_OPTS):
                for r in range(R2):
                    _, new = one(node0 + oj, opt, r, snap, cents, [m, o2])
                    drop(new)
    if w is not None:
        w.close()
    return n


def in_child(fn):
    """Run fn() in an os.fork() copy of this process; wait for it; return ("ok", result) or ("err", text).
    Exactly one process works at a time (owner's fork_scene_tree.py)."""
    import pickle
    import sys
    sys.stdout.flush()
    sys.stderr.flush()
    r, wfd = os.pipe()
    pid = os.fork()
    if pid == 0:
        code = 0
        try:
            os.close(r)
            try:
                out = ("ok", fn())
            except BaseException as e:  # noqa: BLE001 - reported to the parent as an error row
                out = ("err", repr(e)[:300])
            with os.fdopen(wfd, "wb") as f:
                pickle.dump(out, f)
        except BaseException:  # noqa: BLE001
            code = 1
        finally:
            os._exit(code)
    os.close(wfd)
    with os.fdopen(r, "rb") as f:
        raw = f.read()
    _, st = os.waitpid(pid, 0)
    if st != 0 or not raw:
        return ("err", f"child exit status {st}")
    return pickle.loads(raw)


def run_scene_tree_fork(kind: str, objs, obj_index: int, ps: int, emit) -> int:
    """The same tree, nodes, noise seeds and rows as run_scene_tree, with fork restore. Each trial runs in a
    child forked from the process that holds its start state. If the trial is the first failure of its
    option with the object still in bin A, that child is the post-failure state and runs the subtree
    before exiting. Rows are emitted when the scene is complete."""
    nets()                                    # load both networks before the first fork
    with contextlib.redirect_stdout(io.StringIO()):
        w = PilotWorld(objs, ps)
    base = {"kind": kind, "object": w.obj, "obj_index": obj_index, "placement_seed": ps, "restore": "fork"}

    def one(node, opt, r, centres, hist, then=None, nseed=None):
        cool_down(pause_file=PAUSE)
        nseed = noise_seed(kind, obj_index, ps, node, r) if nseed is None else nseed
        row = dict(base, node=node, option=opt, rep=r, noise_seed=nseed, history=hist)

        def go():
            if CAPTURE_START:
                row["start"] = start_state(w)
            with contextlib.redirect_stdout(io.StringIO()):
                g, info = w.make_grasp(opt, nseed, centres)
                res, _ = w.attempt(g, save_state=False)
            res["state_saved"] = bool(res.get("retriable"))
            row.update(info)
            row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], yaw_deg=float(np.degrees(g.yaw)), tip_z=g.tip_z,
                       opening_m=g.opening_m)
            row.update(res)
            row["utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            sub = then(centres + [[row.get("pixel_row"), row.get("pixel_col")]]) if then and res.get("retriable") else []
            return row, sub

        st, v = in_child(go)
        if st == "err":
            row.update(outcome="error", error=v, state_saved=False,
                       utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
            return [row], False
        return [v[0]] + v[1], bool(v[0].get("retriable"))

    def third(m, mi, o2, k):
        def f(c):
            out = []
            node0 = 20 + 4 * (4 * mi + k)
            for oj, opt in enumerate(A2_OPTS):
                for r in range(R2):
                    out += one(node0 + oj, opt, r, c, [m, o2])[0]
            return out
        return f

    def second(m, mi):
        def f(c):
            out = []
            b = 2 + 9 * mi
            for k, opt in enumerate(A2_OPTS):
                kept = False
                for r in range(R1):
                    rows, ok = one(b + k, opt, r, c, [m], None if kept else third(m, mi, opt, k))
                    out += rows
                    kept |= ok
            for k, opt in enumerate(SENS_OPTS):
                for r in range(RSENS):
                    out += one(b + 4 + k, opt, r, c, [m])[0]
            return out + one(b + 8, "oracle", 0, [], [m])[0]
        return f

    allrows = []
    for mi, m in enumerate(("H", "L")):
        kept = False
        for r in range(R0):
            rows, ok = one(mi, m, r, [], [], None if kept else second(m, mi))
            allrows += rows
            kept |= ok
    for r in range(R0):
        allrows += one(O_NODE, "O", r, [], [], nseed=noise_seed(kind, obj_index, ps, 0, r))[0]
    allrows += one(ORACLE0_NODE, "oracle", 0, [], [])[0]
    w.close()
    for row in allrows:
        emit(row)
    return len(allrows)


# ---------------------------------------------------------------- restore check

def _close(a: dict, b: dict) -> dict:
    """Compare two attempt results: outcome identical, pose within 0.1 mm and 0.1 deg."""
    same_outcome = a.get("outcome") == b.get("outcome")
    pa, pb = a.get("final_pose"), b.get("final_pose")
    if pa is None or pb is None:
        return {"ok": same_outcome and (pa is None) == (pb is None), "outcome": same_outcome}
    dpos = 1000.0 * float(np.linalg.norm(np.subtract(pa[:3], pb[:3])))
    drot = quat_angle_deg(pa[3:], pb[3:])
    return {"ok": bool(same_outcome and dpos <= 0.1 and drot <= 0.1), "outcome": same_outcome, "dpos_mm": dpos, "drot_deg": drot}


def _final_pose_any(w: PilotWorld, res: dict):
    if "final_pose" not in res:
        pos, orn = w.poses()[w.object_id]
        res["final_pose"] = list(pos) + list(orn)
    return res


def _ctl_close(a: dict, b: dict) -> bool:
    for k in ("arm_q", "fingers", "constraint_pivot", "constraint_orn", "gripper_base"):
        if float(np.max(np.abs(np.subtract(a[k], b[k])))) > 1e-6:
            return False
    return abs(a["grip_target"] - b["grip_target"]) < 1e-12


def restore_check(out: str, seeds=CHECK_SEEDS, kind="check", fname="restore_check.json") -> bool:
    if RESTORE == "fork":
        return restore_check_fork(out, seeds, kind, fname)
    if RESTORE == "replay":
        return restore_check_replay(out, seeds, kind, fname)
    rows = []
    allok = True
    for oi, obj in enumerate(YCB6):
        for ps in seeds:
            cool_down(pause_file=PAUSE)
            n1 = noise_seed(kind, oi, ps, 0, 0)
            n2 = noise_seed(kind, oi, ps, 2, 0)
            with contextlib.redirect_stdout(io.StringIO()):
                # (iv) fresh first attempt, no save before it
                wf = PilotWorld([obj], ps)
                gA, _ = wf.make_grasp("H", n1, [])
                rA, _ = wf.attempt(gA, save_state=False)
                rA = _final_pose_any(wf, rA)
                # continue uninterrupted into attempt 2 (iii), if attempt 1 failed with the object in bin A
                ctl_unint, rF = None, None
                if rA["outcome"] not in ("success", "lost", "error"):
                    ctl_unint = wf.controller_state()
                    gF, _ = wf.make_grasp("H", n2, [])
                    rF, _ = wf.attempt(gF, save_state=False)
                    rF = _final_pose_any(wf, rF)
                wf.close()
                # restored path
                w = PilotWorld([obj], ps)
                s0 = w.snapshot()
                res = {}
                for tag in ("B", "C"):          # (i) twice from the restored initial state
                    w.restore(s0)
                    g, _ = w.make_grasp("H", n1, [])
                    r_, snap = w.attempt(g, save_state=(tag == "B"))
                    res[tag] = (_final_pose_any(w, r_), snap)
                rB, sB = res["B"]
                rC, _ = res["C"]
                rD = rE = ctl_rest = None
                if sB is not None:              # (ii) twice from the saved post-failure state
                    w.restore(sB)
                    ctl_rest = w.controller_state()
                    gD, _ = w.make_grasp("H", n2, [])
                    rD, _ = w.attempt(gD, save_state=False)
                    rD = _final_pose_any(w, rD)
                    w.restore(sB)
                    gE, _ = w.make_grasp("H", n2, [])
                    rE, _ = w.attempt(gE, save_state=False)
                    rE = _final_pose_any(w, rE)
                w.close()
            checks = {"i_restored_twice": _close(rB, rC), "iv_restored_vs_fresh": _close(rA, rB)}
            if rD is not None:
                checks["ii_postfailure_twice"] = _close(rD, rE)
            if rF is not None and rD is not None:
                checks["iii_restored_vs_uninterrupted"] = _close(rF, rD)
                checks["iii_controller_state"] = {"ok": _ctl_close(ctl_unint, ctl_rest)}
            ok = all(c["ok"] for c in checks.values())
            allok &= ok
            rows.append({"object": obj, "placement_seed": ps, "ok": ok, "checks": checks,
                         "attempt1_outcome": rA["outcome"], "attempt2_checked": rD is not None})
            print(f"restore check {obj} {ps}: {'ok' if ok else 'FAIL'} ({len(checks)} checks)", flush=True)
    json.dump({"all_ok": allok, "restore": RESTORE, "scenes": rows}, open(os.path.join(out, fname), "w"), indent=1)
    return allok


SKIP_FIELDS = {"utc", "restore", "infer_s"}     # timing and labels


def _pose_diff(pa, pb):
    return 1000.0 * float(np.linalg.norm(np.subtract(pa[:3], pb[:3]))), quat_angle_deg(pa[3:], pb[3:])


def _compare(xs, ys) -> dict:
    """Trial-by-trial comparison of two runs of the same scene tree (rows keyed by node and rep):
    outcome identical, final pose within 0.1 mm / 0.1 deg, start state (controller within 1e-6, object
    poses within 0.1 mm / 0.1 deg), no error rows; also exact agreement of every field but SKIP_FIELDS."""
    X = {(r["node"], r["rep"]): r for r in xs}
    Y = {(r["node"], r["rep"]): r for r in ys}
    keys = sorted(set(X) & set(Y))
    bad, exact, dmax = [], 0, [0.0, 0.0]
    for k in keys:
        a, b = X[k], Y[k]
        c = _close(a, b)
        ok = c["ok"] and "error" not in (a.get("outcome"), b.get("outcome"))
        for d in ("dpos_mm", "drot_deg"):
            if d in c:
                dmax[d == "drot_deg"] = max(dmax[d == "drot_deg"], c[d])
        if "start" in a or "start" in b:
            sa, sb = a.get("start"), b.get("start")
            ok &= sa is not None and sb is not None and _ctl_close(sa["ctl"], sb["ctl"]) and len(sa["poses"]) == len(sb["poses"])
            if ok:
                for pa, pb in zip(sa["poses"], sb["poses"]):
                    dp, dr = _pose_diff(pa, pb)
                    ok &= dp <= 0.1 and dr <= 0.1
        if not ok:
            bad.append(list(k))
        exact += all(a.get(f) == b.get(f) for f in (set(a) | set(b)) - SKIP_FIELDS)
    return {"ok": not bad and set(X) == set(Y), "same_trials": set(X) == set(Y), "n": len(keys), "failed": bad[:20],
            "exact_rows": exact, "max_dpos_mm": dmax[0], "max_drot_deg": dmax[1]}


def restore_check_fork(out: str, seeds, kind, fname, objects=None) -> bool:
    """Addendum 5: the full scene tree twice with fork (A, B) and once uninterrupted (U: a fresh world that
    runs the recorded attempt history in order, i.e. replay). (i) A = B at attempt 1, (ii) A = B after a
    failure, (iii) A = U after a failure (attempts 2 and 3, masked options, start controller state),
    (iv) A = U at attempt 1. Every row of every run is saved (test scenes; excluded from all results)."""
    global RESTORE, CAPTURE_START
    rows_out = []
    allok = True
    CAPTURE_START = True
    fn_rows = os.path.join(out, fname.replace(".json", "_rows.jsonl"))
    open(fn_rows, "w").close()
    try:
        for obj in (objects or YCB6):
            oi = YCB6.index(obj)
            for ps in seeds:
                t0 = time.time()
                runs = {}
                for tag, method in (("A", "fork"), ("B", "fork"), ("U", "replay")):
                    RESTORE = method
                    rr = []
                    run_scene_tree(kind, [obj], oi, ps, rr.append)
                    runs[tag] = rr
                    with open(fn_rows, "a") as f:
                        for r in rr:
                            f.write(json.dumps(dict(r, check_run=tag)) + "\n")
                RESTORE = "fork"
                A, B, U = runs["A"], runs["B"], runs["U"]
                first = lambda rows: [r for r in rows if not r["history"]]       # noqa: E731
                post = lambda rows: [r for r in rows if r["history"]]            # noqa: E731
                checks = {"i_fork_twice_attempt1": _compare(first(A), first(B)),
                          "ii_fork_twice_after_failure": _compare(post(A), post(B)),
                          "iii_fork_vs_uninterrupted_after_failure": _compare(post(A), post(U)),
                          "iv_fork_vs_uninterrupted_attempt1": _compare(first(A), first(U))}
                errs = {t: sum(r.get("outcome") == "error" for r in rr) for t, rr in runs.items()}
                ok = all(c["ok"] for c in checks.values()) and not any(errs.values())
                allok &= ok
                counts = {"trials": len(A), "after_failure": len(post(A)),
                          "attempt3": sum(len(r["history"]) == 2 for r in A),
                          "masked_after_failure": sum("m" in r["option"][1:] for r in post(A)),
                          "exact_A_B": checks["i_fork_twice_attempt1"]["exact_rows"] + checks["ii_fork_twice_after_failure"]["exact_rows"],
                          "exact_A_U": checks["iii_fork_vs_uninterrupted_after_failure"]["exact_rows"] + checks["iv_fork_vs_uninterrupted_attempt1"]["exact_rows"]}
                rows_out.append({"object": obj, "placement_seed": ps, "ok": ok, "errors": errs, "counts": counts,
                                 "checks": checks, "seconds": round(time.time() - t0, 1)})
                print(f"restore check (fork) {obj} {ps}: {'ok' if ok else 'FAIL'} ({counts['trials']} trials, "
                      f"{counts['after_failure']} after a failure, {counts['attempt3']} at attempt 3, exact A=B "
                      f"{counts['exact_A_B']}, A=U {counts['exact_A_U']}; {time.time() - t0:.0f} s; Tctl {tctl()})", flush=True)
                json.dump({"all_ok": allok, "restore": "fork", "done": len(rows_out), "scenes": rows_out},
                          open(os.path.join(out, fname), "w"), indent=1)
    finally:
        RESTORE, CAPTURE_START = "fork", False
    return allok


def restore_check_replay(out: str, seeds, kind, fname) -> bool:
    """The four checks of §3 item 2 for the replay method (candidate). The 'restored' state is a fresh
    world that re-runs attempt 1; (iii) compares it with one world that runs attempts 1 and 2 directly."""
    rows = []
    allok = True
    for oi, obj in enumerate(YCB6):
        for ps in seeds:
            cool_down(pause_file=PAUSE)
            n1 = noise_seed(kind, oi, ps, 0, 0)
            n2 = noise_seed(kind, oi, ps, 2, 0)
            with contextlib.redirect_stdout(io.StringIO()):
                wf = PilotWorld([obj], ps)                       # uninterrupted: attempt 1, then attempt 2
                gA, _ = wf.make_grasp("H", n1, [])
                rA, _ = wf.attempt(gA, save_state=False)
                rA = _final_pose_any(wf, rA)
                ctl_unint = rF = None
                if rA.get("retriable"):
                    ctl_unint = wf.controller_state()
                    gF, _ = wf.make_grasp("H", n2, [])
                    rF, _ = wf.attempt(gF, save_state=False)
                    rF = _final_pose_any(wf, rF)
                wf.close()
                res = {}
                for tag in ("B", "C"):                           # (i), (iv): attempt 1 in fresh worlds
                    w = PilotWorld([obj], ps)
                    g, _ = w.make_grasp("H", n1, [])
                    r_, _ = w.attempt(g, save_state=False)
                    res[tag] = _final_pose_any(w, r_)
                    w.close()
                rB, rC = res["B"], res["C"]
                rD = rE = ctl_rest = None
                if rB.get("retriable"):                          # (ii), (iii): replay attempt 1, then attempt 2
                    steps = [_step("H", n1, [], rB)]
                    out_ = []
                    for _ in range(2):
                        w = replay_world([obj], ps, steps)
                        ctl = w.controller_state()
                        g, _ = w.make_grasp("H", n2, [])
                        r_, _ = w.attempt(g, save_state=False)
                        out_.append((_final_pose_any(w, r_), ctl))
                        w.close()
                    (rD, ctl_rest), (rE, _) = out_
            checks = {"i_restored_twice": _close(rB, rC), "iv_restored_vs_fresh": _close(rA, rB)}
            if rD is not None:
                checks["ii_postfailure_twice"] = _close(rD, rE)
            if rF is not None and rD is not None:
                checks["iii_restored_vs_uninterrupted"] = _close(rF, rD)
                checks["iii_controller_state"] = {"ok": _ctl_close(ctl_unint, ctl_rest)}
            ok = all(c["ok"] for c in checks.values())
            allok &= ok
            rows.append({"object": obj, "placement_seed": ps, "ok": ok, "checks": checks,
                         "attempt1_outcome": rA["outcome"], "attempt2_checked": rD is not None})
            print(f"restore check (replay) {obj} {ps}: {'ok' if ok else 'FAIL'} ({len(checks)} checks)", flush=True)
    json.dump({"all_ok": allok, "restore": RESTORE, "scenes": rows}, open(os.path.join(out, fname), "w"), indent=1)
    return allok


# ---------------------------------------------------------------- screening and clutter gate

def screen(out: str, objects) -> None:
    """EGAD screen (§4.1): hand-placed oracle band search only; no grasp is executed."""
    rows = []
    for obj in objects:
        found = 0
        for ps in SCREEN_SEEDS:
            cool_down(pause_file=PAUSE)
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    w = PilotWorld([obj], ps)
                    try:
                        w.oracle_grasp()
                        found += 1
                    except RuntimeError:
                        pass
                    w.close()
                except RuntimeError:
                    pass
        rows.append({"object": obj, "placements_with_band": found, "qualifies": found >= 8})
        print(f"screen {obj}: {found}/10", flush=True)
    json.dump(rows, open(os.path.join(out, "screening.json"), "w"), indent=1)


def clutter_scenes(pool):
    rng = np.random.default_rng(3000)
    return [(ps, sorted(rng.choice(pool, 3, replace=False).tolist())) for ps in CLUTTER_SEEDS]


def clutter_gate(out: str, pool) -> None:
    rows = []
    for ps, objs in clutter_scenes(pool):
        cool_down(pause_file=PAUSE)
        ok, why = False, ""
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                w = PilotWorld(objs, ps)
                ok = all(w.in_bin_a(o) for o in w.object_ids)
                why = "" if ok else "object outside bin A"
                w.close()
            except RuntimeError as e:
                why = repr(e)[:200]
        rows.append({"placement_seed": ps, "objects": objs, "settled_in_bin_a_view_clear": ok, "why": why})
        print(f"clutter gate {ps}: {'ok' if ok else 'fail'}", flush=True)
    frac = sum(r["settled_in_bin_a_view_clear"] for r in rows) / len(rows)
    json.dump({"fraction_ok": frac, "passes": frac >= 0.9, "scenes": rows}, open(os.path.join(out, "clutter_gate.json"), "w"), indent=1)


# ---------------------------------------------------------------- driver

PAUSE = None


def write_status(out, stage, done_trials, done_scenes, total_scenes, errors, t_start):
    el = time.time() - t_start
    rate = done_scenes / el if el > 0 and done_scenes else None
    eta = (dt.datetime.now() + dt.timedelta(seconds=(total_scenes - done_scenes) / rate)).strftime("%Y-%m-%d %H:%M") if rate else "unknown"
    open(os.path.join(out, "STATUS.md"), "w").write(
        f"# Pilot status ({stage})\n\nUpdated {dt.datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
        f"- scenes done: {done_scenes} / {total_scenes}\n- trials done: {done_trials}\n- errors: {errors}\n"
        f"- Tctl now: {tctl()} C\n- elapsed: {el / 3600:.2f} h\n- estimated finish of this stage: {eta}\n\n"
        "No outcomes are shown here (blinded until the analysis code is committed).\n")


def objects_list(out):
    sc = os.path.join(out, "objects.json")
    return json.load(open(sc))["objects"] if os.path.exists(sc) else list(YCB6)


def run_tree(out: str, clutter: bool) -> None:
    os.makedirs(os.path.join(out, "trials"), exist_ok=True)
    objs = objects_list(out)
    jobs = ([("clutter", list(o), objs.index(o[0]) if o[0] in objs else 0, ps) for ps, o in clutter_scenes(objs)] if clutter
            else [("pilot", [o], i, ps) for i, o in enumerate(objs) for ps in PILOT_SEEDS])
    t0 = time.time()
    done_trials = errors = done_scenes = 0
    for kind, ol, oi, ps in jobs:
        fn = os.path.join(out, "trials", f"{'clutter' if clutter else ol[0]}.jsonl")
        key = f"{'+'.join(ol)}|{ps}"
        if os.path.exists(fn) and any(json.loads(l).get("scene_done") == key for l in open(fn)):
            done_scenes += 1
            continue
        if not clutter and ps == PILOT_SEEDS[0]:
            thermal_wait()
        cnt = {"n": 0, "err": 0}
        with open(fn, "a") as f:
            def emit(row):
                f.write(json.dumps(row) + "\n")
                f.flush()
                cnt["n"] += 1
                cnt["err"] += row.get("outcome") == "error"
            try:
                run_scene_tree(kind, ol, oi, ps, emit)
            except Exception as e:  # noqa: BLE001 - scene-level error is logged, run continues
                f.write(json.dumps({"scene_error": key, "error": repr(e)[:300]}) + "\n")
                cnt["err"] += 1
            f.write(json.dumps({"scene_done": key, "trials": cnt["n"],
                                "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}) + "\n")
        done_trials += cnt["n"]
        errors += cnt["err"]
        done_scenes += 1
        write_status(out, "clutter-tree" if clutter else "tree", done_trials, done_scenes, len(jobs), errors, t0)
        print(f"{dt.datetime.now():%H:%M} scenes {done_scenes}/{len(jobs)} trials {done_trials} errors {errors} Tctl {tctl()}", flush=True)


def thermal_wait():
    cool_down(pause_file=PAUSE)


def main():
    global PAUSE, RESTORE
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["restore-check", "screen", "clutter-gate", "tree", "clutter-tree"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--objects", nargs="*", help="for 'screen': object names to screen")
    ap.add_argument("--restore", choices=["fork", "replay", "state"], default="fork",
                    help="fork = owner's decision (Addendum 5); replay = approved fallback; state = failed (Addendum 2)")
    ap.add_argument("--dev-seeds", type=int, nargs="*",
                    help="restore-check on development seeds (1700-1799) instead of 1800-1809; writes restore_check_dev.json")
    a = ap.parse_args()
    RESTORE = a.restore
    os.makedirs(a.out, exist_ok=True)
    PAUSE = os.path.join(a.out, "PAUSE")
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "sim", "scripts/q3_pilot_tree.py"],
                                capture_output=True, text=True).stdout.strip())
    with open(os.path.join(a.out, "manifest.jsonl"), "a") as f:
        f.write(json.dumps({"stage": a.stage, "commit": git, "code_dirty": dirty, "start_utc":
                            dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                            "ycb_root": os.environ.get("EDGE_ARM_YCB_ROOT", "default"), "restore": RESTORE,
                            "dev_seeds": a.dev_seeds}) + "\n")
    if a.stage in ("tree", "clutter-tree") and dirty:
        raise SystemExit("trial code has uncommitted changes; commit before running pilot trials")
    if a.stage == "restore-check" and a.dev_seeds:
        assert all(1700 <= x <= 1799 for x in a.dev_seeds), "development seeds are 1700-1799"
        ok = restore_check(a.out, tuple(a.dev_seeds), "dev", "restore_check_dev.json")
        print("DEV RESTORE CHECK", "PASSED" if ok else "FAILED")
        raise SystemExit(0 if ok else 2)
    if a.stage == "restore-check":
        ok = restore_check(a.out)
        print("RESTORE CHECK", "PASSED" if ok else "FAILED")
        raise SystemExit(0 if ok else 2)
    if a.stage == "screen":
        screen(a.out, a.objects)
    elif a.stage == "clutter-gate":
        clutter_gate(a.out, objects_list(a.out))
    else:
        run_tree(a.out, clutter=a.stage == "clutter-tree")


if __name__ == "__main__":
    main()
