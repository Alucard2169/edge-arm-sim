"""Per-pick signals for the phase-4 one-day check (docs/phase4/plan.md sections 2 and 5).

Frozen code (sim/, scripts/q3_pilot_tree.py, scripts/q8_crop_wall_trials.py) is imported, never changed.
Everything here runs in the corrected setup e: camera at H_E = 0.495 m above bin A, perception with the stored
(nominal) camera pose.

Signals
- bin_offset(): bin-to-camera. In the raw perception image (before the bin mask), points of the lower inner wall
  faces (4-30 mm above the floor) inside a +-30 mm band around each stored wall plane, deprojected with the STORED
  camera pose. Per image row (x walls) or column (y walls) the median wall coordinate; then the median over rows.
  Bin centre estimate minus the stored centre, in metres. A camera moved by d gives about -d; a bin moved by b, +b.
- SigCycle: PilotCycle that records, without changing the cycle,
    at DESCEND entry (gripper stopped at approach height): arm-to-camera residual = centroid of the gripper's
      pixels in the ACTUAL camera's noisy depth, deprojected with the STORED pose, minus the centroid of the same
      gripper rendered at the pose the robot BELIEVES (actual pose minus any parking offset), by the stored camera,
      in the Perceiver's kinematic-copy client;
    at LIFT entry (fingers closed): opening and finger joint force, object pose in the finger-tip frame;
    at the end of LIFT: object pose in the finger-tip frame again -> slip (mm).
"""
from __future__ import annotations

import numpy as np
import pybullet as p

import scripts.q3_pilot_tree as PT
from sim.grasp import GraspState
from sim.grasp_perception import OverheadCamera, noisy_depth

Z_LO, Z_HI, BAND, CORNER = 0.004, 0.030, 0.030, 0.030


def bin_offset(depth, cam_model: OverheadCamera, spec, min_lines=20):
    """Return (dx, dy, n_lines per side dict). NaN for an axis whose two walls are not both found."""
    pts = cam_model.deproject(depth)
    valid = depth > 0
    cx, cy = spec.center_xy
    L, W, _ = spec.inner_size
    fz = spec.wall_thickness
    z = pts[..., 2]
    zband = valid & (z > fz + Z_LO) & (z < fz + Z_HI)
    est, nl = {}, {}
    for side, axis, sign in (("x+", 0, 1), ("x-", 0, -1), ("y+", 1, 1), ("y-", 1, -1)):
        c = (cx, cy)[axis]
        half = (L, W)[axis] / 2
        other = 1 - axis
        oc, ohalf = (cx, cy)[other], (L, W)[other] / 2
        m = zband & (np.abs(pts[..., axis] - (c + sign * half)) < BAND) & (np.abs(pts[..., other] - oc) < ohalf - CORNER)
        # one estimate per image line crossing this wall: rows for x walls, columns for y walls
        # (the image x axis is world -y and image rows run along world x for this camera; use both, keep lines with points)
        vals = []
        lines = np.argwhere(m)
        if len(lines):
            # group by the image line most parallel to the wall: bin the other-axis coordinate in 2 mm slices
            o = pts[..., other][m]
            a = pts[..., axis][m]
            sl = np.floor((o - (oc - ohalf)) / 0.002).astype(int)
            for k in np.unique(sl):
                vals.append(np.median(a[sl == k]))
        nl[side] = len(vals)
        est[side] = float(np.median(vals)) if len(vals) >= min_lines else np.nan
    dx = (est["x+"] + est["x-"]) / 2 - cx
    dy = (est["y+"] + est["y-"]) / 2 - cy
    return float(dx), float(dy), nl


class SigCycle(PT.PilotCycle):
    """Set the class attribute CTX = dict(w, per, cam_actual, park_eps (dx, dy), seed) before an attempt."""
    CTX: dict = {}
    REC: dict = {}

    def _tip_frame_obj(self):
        cid = self.world.client_id
        tp, to = self.robot.arm.gripper.get_fingertip_pose()
        op, oo = p.getBasePositionAndOrientation(self._target_object_id, physicsClientId=cid)
        ip, io = p.invertTransform(tp.tolist(), to.tolist())
        rp, _ = p.multiplyTransforms(ip, io, op, oo)
        return np.array(rp)

    def _arm_residual(self):
        ctx = self.CTX
        w, per = ctx["w"], ctx["per"]
        cid = w.world.client_id
        g = w.robot.arm.gripper
        # observed: actual camera, sensor noise, stored pose
        cam_a = ctx["cam_actual"]
        _, d = cam_a.render(cid)
        seg = cam_a.segmentation(cid)
        dn = noisy_depth(d, np.random.default_rng(ctx["seed"] + 7))
        mo = (seg == g.body_id) & (dn > 0)
        # believed: kinematic copy at actual joints, base and gripper shifted back by the parking offset
        ex, ey = ctx.get("park_eps", (0.0, 0.0))
        sh = per.sh
        arm = w.robot.arm
        bp, bo = p.getBasePositionAndOrientation(arm.body_id, physicsClientId=cid)
        p.resetBasePositionAndOrientation(per.sh_arm, [bp[0] - ex, bp[1] - ey, bp[2]], bo, physicsClientId=sh)
        for idx, val in zip(arm.joint_indices, arm.get_joint_positions()):
            p.resetJointState(per.sh_arm, idx, float(val), physicsClientId=sh)
        gp, go = p.getBasePositionAndOrientation(g.body_id, physicsClientId=cid)
        p.resetBasePositionAndOrientation(per.sh_grip, [gp[0] - ex, gp[1] - ey, gp[2]], go, physicsClientId=sh)
        for j in range(p.getNumJoints(g.body_id, physicsClientId=cid)):
            p.resetJointState(per.sh_grip, j, p.getJointState(g.body_id, j, physicsClientId=cid)[0], physicsClientId=sh)
        _, dp = per.cam_e.render(sh)
        sp = per.cam_e.segmentation(sh)
        mp = sp == per.sh_grip
        rec = {"arm_npix_obs": int(mo.sum()), "arm_npix_pred": int(mp.sum())}
        if mo.sum() >= 20 and mp.sum() >= 20:
            po = per.cam_e.deproject(dn)[mo].mean(0)
            pp = per.cam_e.deproject(dp)[mp].mean(0)
            rec.update(arm_rx=float(po[0] - pp[0]), arm_ry=float(po[1] - pp[1]), arm_rz=float(po[2] - pp[2]))
        # put the copy back at the actual base (the wall check uses it)
        p.resetBasePositionAndOrientation(per.sh_arm, bp, bo, physicsClientId=sh)
        return rec

    def _enter_state(self, new_state, now):
        try:
            if new_state == GraspState.DESCEND and "arm_npix_obs" not in self.REC:
                self.REC.update(self._arm_residual())
            if new_state == GraspState.LIFT and "close_width_m" not in self.REC:
                g = self.robot.arm.gripper
                st = p.getJointStates(g.body_id, g.finger_joint_indices, physicsClientId=self.world.client_id)
                self.REC.update(close_width_m=2.0 * g.get_opening(),
                                finger_force_n=float(np.mean([abs(s[3]) for s in st])))
                self.REC["_rel0"] = self._tip_frame_obj().tolist()
            if self.state == GraspState.LIFT and new_state == GraspState.TRANSIT and "slip_mm" not in self.REC:
                r1 = self._tip_frame_obj()
                if "_rel0" in self.REC:
                    self.REC["slip_mm"] = float(1000 * np.linalg.norm(r1 - np.array(self.REC["_rel0"])))
        except Exception as e:  # noqa: BLE001 - a signal failure must never change the attempt
            self.REC.setdefault("signal_errors", []).append(repr(e)[:120])
        super()._enter_state(new_state, now)
