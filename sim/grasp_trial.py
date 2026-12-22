"""One single-object pick-and-place trial with a physical (friction) hold (P1-2, steps 4.3-4.4).

A trial: fresh world, one object dropped in bin A at a seeded placement,
a grasp (hand-placed oracle or network prediction), then the full FSM:
approach, descend, close, lift, AGV transit, release over bin B.
Success = object resting in bin B at the end [observed].

Choices for P1-2, all recorded in the trial rows:
- The arm is mounted 0.10 m forward of the AGV's top centre (s8: 0.0),
  with the AGV parked at 1.0 m as in s8, so a vertical tool reaches the
  whole bin interior: max fingertip error 2.0 mm over 360 targets,
  against 44 mm at the far corners with the centre mount. (Parking the
  AGV closer instead would overlap bin A's wall: its front face is
  0.3 m ahead of its centre and the wall is at x = 1.34.)
- Fingertips go `grasp_depth_m` below the sensed surface at the grasp
  centre, but no lower than `min_tip_above_floor_m`.
"""

from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field

import numpy as np

from sim.agv import AGVConfig, Waypoint
from sim.arm import ArmConfig
from sim.grasp import GraspConfig, GraspCycle, GraspTarget
from sim.gripper import GRIPPER_MAX_OPENING, GripperConfig
from sim.grasp_perception import OverheadCamera, mask_to_bin
from sim.robot import Robot, RobotConfig
from sim.scene import ObjectSpec, Scene, SceneConfig, ycb_root
from sim.world import World, WorldConfig

FINGER_WIDTH_M = 0.025      # finger extent across the closing axis [code: simple_gripper.urdf]


@dataclass
class TrialConfig:
    park_x: float = 1.0
    arm_mount_forward_m: float = 0.10
    robot_hz: float = 240.0          # robot control rate = physics rate [choice]
    agv_yaw_rate_rps: float = np.radians(90.0)   # [choice]; None snaps (s8 default)
    grasp_depth_m: float = 0.02
    width_margin_m: float = 0.01      # network grasps: opening = predicted width + this, max 6 cm [choice]
    opening_clearance_m: float = 0.005   # oracle: band must be this much narrower than the opening
    com_radius_m: float = 0.025         # oracle: band centre this close to the CoM [choice]
    parallel_tol_m: float = 0.005    # oracle: max width difference between the finger's edges [choice]
    min_tip_above_floor_m: float = 0.005
    settle_s: float = 2.0
    camera_height: float = 0.6        # overhead camera height (m); scale study varies it
    # Spawn objects at least half their largest size plus this far from the
    # walls [choice]: the xArm wrist (about 7.5 cm across) is inside the bin
    # at grasp height and cannot grasp closer (calibration run 4).
    wall_clearance_m: float = 0.04
    timeout_s: float = 60.0
    # Finger pad friction 1.0 (PyBullet default 0.5) [choice, calibrated]:
    # hand-placed grasps succeed 96.7% with it against 82-86% at 0.5
    # (results/p1-2-calib-*). PyBullet multiplies the two coefficients, so
    # the effective value is 0.3-0.8 with the YCB objects' own friction.
    finger_friction: float | None = 1.0
    finger_force_n: float = 20.0
    object_friction: float | None = None      # None = URDF value
    gui: bool = False


def object_spec(name: str) -> ObjectSpec:
    """'YcbX' for a YCB model, 'EgadX' for a prepared EGAD mesh (Phase 2,
    scripts/q3_prepare_egad.py; loaded like a YCB model from ycb_root()),
    or a primitive: 'box_LxWxH' / 'cyl_DxH' in cm."""
    if name.startswith(("Ycb", "Egad")):
        return ObjectSpec(shape="ycb", size=(), mass=0.0, rgba=(1, 1, 1, 1), ycb_name=name)
    kind, dims = name.split("_")
    d = [float(v) / 100.0 for v in dims.split("x")]
    if kind == "box":
        return ObjectSpec(shape="box", size=(d[0] / 2, d[1] / 2, d[2] / 2), mass=0.05, rgba=(0.9, 0.2, 0.2, 1))
    if kind == "cyl":
        return ObjectSpec(shape="cylinder", size=(d[0] / 2, d[1]), mass=0.05, rgba=(0.2, 0.6, 0.9, 1))
    raise ValueError(name)


def object_extent_m(name: str) -> float:
    """Largest dimension, for the spawn margin."""
    if name.startswith(("Ycb", "Egad")):
        path = os.path.join(ycb_root(), name, "collision_vhacd.obj")
        v = np.array([list(map(float, ln.split()[1:4])) for ln in open(path) if ln.startswith("v ")])
        return float(np.ptp(v, 0).max())
    return max(float(x) for x in name.split("_")[1].split("x")) / 100.0


class Trial:
    """World, robot and one-object scene, ready for a grasp."""

    def __init__(self, obj: str, placement_seed: int, cfg: TrialConfig | None = None):
        import pybullet as p
        self.cfg = cfg or TrialConfig()
        self.obj = obj
        self.world = World(WorldConfig(gui=self.cfg.gui, realtime=self.cfg.gui))
        self.world.reset()
        sc = SceneConfig(objects=(object_spec(obj),), placement_seed=placement_seed,
                         spawn_margin=min(object_extent_m(obj) / 2 + self.cfg.wall_clearance_m, 0.13))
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
        self.object_id = self.scene.object_ids[0]
        if self.cfg.object_friction is not None:
            p.changeDynamics(self.object_id, -1, lateralFriction=self.cfg.object_friction,
                             physicsClientId=self.world.client_id)
        self.world.register_callback(rate_hz=self.cfg.robot_hz, fn=self.robot.step_callback)
        self.camera = OverheadCamera(sc.bin_a.center_xy, height=self.cfg.camera_height)
        self._clear_camera_view()
        self.world.run_for(self.cfg.settle_s)
        self._check_view_clear()

    def _clear_camera_view(self) -> None:
        """Move the arm back towards the AGV and up, out of the overhead
        camera's view cone, as a fixed-camera cell does before imaging. The
        arm stays there; the FSM's APPROACH starts from this pose."""
        tip = np.array([self.cfg.park_x + self.cfg.arm_mount_forward_m + 0.15, 0.0, 0.35])
        cyc = GraspCycle(self.world, self.robot, self.scene, GraspConfig(hold_mode="friction"))
        q, _ = cyc.solve_tip_ik(tip, yaw=0.0)
        self.robot.arm.set_joint_positions(q)

    def _check_view_clear(self) -> None:
        """No robot pixel inside the bin footprint (pixels outside it are
        replaced by mask_to_bin; the AGV's front edge shows in the last row)."""
        seg = self.camera.segmentation(self.world.client_id)
        _, d = self.camera.render(self.world.client_id)
        pts = self.camera.deproject(d)
        b = self.scene.cfg.bin_a
        inside = ((np.abs(pts[..., 0] - b.center_xy[0]) < b.inner_size[0] / 2)
                  & (np.abs(pts[..., 1] - b.center_xy[1]) < b.inner_size[1] / 2))
        robot_ids = {self.robot.arm.body_id, self.robot.arm.gripper.body_id, self.robot.agv.body_id}
        seen = robot_ids & set(np.unique(seg[inside]).tolist())
        if seen:
            raise RuntimeError(f"robot bodies {seen} visible to the overhead camera")

    def render_depth(self) -> np.ndarray:
        """Clean depth with the known-workspace mask applied."""
        _, d = self.camera.render(self.world.client_id)
        return mask_to_bin(d, self.camera, self.scene.cfg.bin_a)

    def tip_z(self, surface_z: float) -> float:
        floor = self.scene.cfg.bin_a.wall_thickness
        return max(surface_z - self.cfg.grasp_depth_m, floor + self.cfg.min_tip_above_floor_m)

    def oracle_grasp(self) -> GraspTarget:
        """Hand-placed grasp from the clean top view: across the narrowest
        finger-width band of the object whose width is the same at both
        edges of the finger (symmetric contact), at its centre, fully open.
        Only bands centred within com_radius_m of the centre of mass (top
        view) are considered, widened in 1.5 cm steps if none qualifies;
        a grasp far from it lets the object pivot out in transit."""
        import pybullet as p
        com = np.array(p.getBasePositionAndOrientation(self.object_id, physicsClientId=self.world.client_id)[0][:2])
        pts = self.camera.deproject(self.render_depth())
        floor = self.scene.cfg.bin_a.wall_thickness
        obj = pts[pts[..., 2] > floor + 0.003]
        xy, z = obj[:, :2], obj[:, 2]
        cands = []
        for th in np.radians(np.arange(0, 180, 5)):
            u = xy @ [np.cos(th), np.sin(th)]
            v = xy @ [-np.sin(th), np.cos(th)]
            for v0 in np.arange(v.min(), v.max() - FINGER_WIDTH_M + 1e-9, 0.005):
                sel = (v >= v0) & (v < v0 + FINGER_WIDTH_M)
                if sel.sum() < 30 or np.ptp(v[sel]) < 0.8 * FINGER_WIDTH_M:
                    continue
                w = float(np.ptp(u[sel]))
                if w < 0.005 or w > 2 * GRIPPER_MAX_OPENING - self.cfg.opening_clearance_m:
                    continue
                # Symmetric contact: the object's width along the closing axis
                # must match at the two edges of the finger. A band across a
                # corner or a wedge has a short chord whose width changes
                # monotonically across the finger, and the fingers slide off.
                # A band through the middle of a round object is symmetric.
                us, vs = u[sel], v[sel]
                edges = np.linspace(v0, v0 + FINGER_WIDTH_M, 6)
                ends = [us[(vs >= edges[0]) & (vs < edges[1])], us[(vs >= edges[-2]) & (vs <= edges[-1])]]
                if min(len(e) for e in ends) < 3 or abs(np.ptp(ends[0]) - np.ptp(ends[1])) > self.cfg.parallel_tol_m:
                    continue
                uc = (u[sel].max() + u[sel].min()) / 2
                vc = v0 + FINGER_WIDTH_M / 2
                centre = uc * np.array([np.cos(th), np.sin(th)]) + vc * np.array([-np.sin(th), np.cos(th)])
                cands.append((w, th, centre, float(z[sel].max()), float(np.linalg.norm(centre - com))))
        if not cands:
            raise RuntimeError(f"no graspable band found for {self.obj}")
        r = self.cfg.com_radius_m
        while not [c for c in cands if c[4] <= r]:
            r += 0.015
        w, th, centre, top, dist = min((c for c in cands if c[4] <= r), key=lambda c: c[0])
        self.oracle_band_width_m = w
        self.oracle_com_dist_m = dist
        return GraspTarget(xy=(float(centre[0]), float(centre[1])), yaw=float(th),
                           tip_z=self.tip_z(top), opening_m=2 * GRIPPER_MAX_OPENING)

    def com_xy(self) -> np.ndarray:
        import pybullet as p
        return np.array(p.getBasePositionAndOrientation(self.object_id, physicsClientId=self.world.client_id)[0][:2])

    def sensed_depth(self, noise_seed: int) -> np.ndarray:
        """What the robot's camera delivers: masked render, sensor noise
        (sim.grasp_perception.noisy_depth), then GG-CNN inpainting."""
        from sim.grasp_perception import inpaint, noisy_depth
        return inpaint(noisy_depth(self.render_depth(), np.random.default_rng(noise_seed)))

    def network_grasp(self, model: str, net, depth_m: np.ndarray, codec: str | None = None,
                      input_mode: str = "resize", fit_gripper: bool = False):
        """Grasp from a network on `depth_m`, optionally sent through a depth
        codec first (the offload path). Returns (GraspTarget, info). The pose
        uses the depth the network saw, as the edge would.
        Post-hoc variants (P1-2, decided after seeing results/p1-2-7f879c5):
        input_mode="crop" for GR-ConvNet; fit_gripper=True takes the best
        grasp whose predicted width plus the margin fits the opening."""
        from sim.depth_codec import roundtrip
        from sim.grasp_perception import CROP_OFFSET, network_input, predict, to_world
        d, nbytes = roundtrip(depth_m, codec)
        width_ok = None
        if fit_gripper:
            f = self.camera.focal_px
            max_w = 2 * GRIPPER_MAX_OPENING - self.cfg.width_margin_m

            def width_ok(w_px, rows, cols):
                z = d[np.clip(np.round(rows).astype(int), 0, d.shape[0] - 1),
                      np.clip(np.round(cols).astype(int), 0, d.shape[1] - 1)]
                return w_px * z / f <= max_w
        crop = CROP_OFFSET if (model == "grconvnet" and input_mode == "crop") else None
        pg, _ = predict(net, network_input(d, model, input_mode), crop_offset=crop, width_ok=width_ok)
        wg = to_world(pg, d, self.camera)
        opening = float(np.clip(wg.width_m + self.cfg.width_margin_m, 0.01, 2 * GRIPPER_MAX_OPENING))
        g = GraspTarget(xy=(float(wg.position[0]), float(wg.position[1])), yaw=wg.yaw,
                        tip_z=self.tip_z(float(wg.position[2])), opening_m=opening)
        info = {"quality": pg.quality, "angle_rad": pg.angle, "width_px": pg.width_px, "width_m": wg.width_m,
                "pixel_row": pg.row, "pixel_col": pg.col, "surface_z": float(wg.position[2]),
                "infer_s": pg.infer_s, "encoded_bytes": nbytes,
                "depth_err_mm": float(np.abs(d - depth_m).mean() * 1000.0)}
        return g, info

    def run(self, grasp: GraspTarget) -> dict:
        cycle = GraspCycle(self.world, self.robot, self.scene, GraspConfig(hold_mode="friction"))
        self.world.register_callback(rate_hz=30.0, fn=cycle.tick)
        cycle.start(self.object_id, grasp=grasp)
        self.world.run_for(self.cfg.timeout_s, should_stop=cycle.is_done)
        return {"final_state": cycle.state.value, "timeout_state": cycle.timeout_state, "lifted": cycle.lifted,
                "success": bool(cycle.state.value == "done" and cycle.object_in_bin_b())}

    def close(self) -> None:
        self.world.close()


def config_record(cfg: TrialConfig) -> dict:
    return asdict(cfg)
