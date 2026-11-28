"""Friction hold, constraint-driven gripper, AGV turn limit (P1-2 step 4.3, W19)."""

import numpy as np
import pytest

p = pytest.importorskip("pybullet")

from sim.agv import AGV, AGVConfig, Waypoint  # noqa: E402
from sim.grasp import GraspConfig, GraspCycle, GraspTarget  # noqa: E402
from sim.grasp_trial import Trial, TrialConfig  # noqa: E402
from sim.world import World, WorldConfig  # noqa: E402


def _agv(rate):
    w = World(WorldConfig(gui=False))
    w.reset()
    agv = AGV(w, AGVConfig(cruise_speed=0.5, max_yaw_rate_rps=rate, waypoints=(
        Waypoint(xy=(1.0, 0.0), dwell_s=1e9, face_xy=(1.5, 0.0)),
        Waypoint(xy=(-1.0, 0.0), dwell_s=1e9, face_xy=(-1.5, 0.0)))))
    agv.reset()
    w.register_callback(rate_hz=30.0, fn=agv.control_step)
    return w, agv


def _yaw(agv):
    return np.degrees(p.getEulerFromQuaternion(agv.pose()[1].tolist())[2])


def test_agv_default_heading_snaps():
    w, agv = _agv(None)
    agv.resume()
    w.run_for(0.2)
    assert abs(abs(_yaw(agv)) - 180) < 1e-6


def test_agv_turn_rate_limit():
    w, agv = _agv(np.radians(90))
    agv.resume()
    w.run_for(1.0)                       # 1 s at 90 deg/s: half-way round, not moved
    assert 75 < abs(_yaw(agv)) < 105
    assert agv.pose()[0][0] == pytest.approx(1.0)
    w.run_for(6.0)                       # turn done, 2 m at 0.5 m/s takes 4 s
    assert agv.is_at_waypoint(1)
    assert abs(abs(_yaw(agv)) - 180) < 1e-3


def test_constraint_drive_follows_arm():
    t = Trial("box_3x3x3", 0)
    g = t.robot.arm.gripper
    tip, _ = g.get_fingertip_pose()
    want = g.fingertip_for_ee(*t.robot.arm.get_ee_pose())
    assert np.linalg.norm(tip - want) < 0.003
    t.close()


def test_friction_mode_requires_constraint_drive():
    t = Trial("box_3x3x3", 0)
    t.robot.arm.gripper.cfg.drive = "teleport"
    c = GraspCycle(t.world, t.robot, t.scene, GraspConfig(hold_mode="friction"))
    with pytest.raises(ValueError):
        c.start(t.object_id, grasp=t.oracle_grasp())
    t.robot.arm.gripper.cfg.drive = "constraint"
    t.close()


def test_hand_placed_grasp_delivers_by_friction():
    t = Trial("box_3x3x3", 0, TrialConfig(finger_friction=1.0))
    r = t.run(t.oracle_grasp())
    t.close()
    assert r["lifted"] and r["success"]


def test_grasp_beside_object_does_not_deliver():
    """W19: in friction mode a wrong grasp pose fails physically."""
    t = Trial("box_3x3x3", 0, TrialConfig(finger_friction=1.0))
    g = t.oracle_grasp()
    off = GraspTarget(xy=(g.xy[0] - 0.08, g.xy[1]), yaw=g.yaw, tip_z=g.tip_z, opening_m=g.opening_m)
    r = t.run(off)
    t.close()
    assert not r["lifted"] and not r["success"]


def test_oracle_prefers_symmetric_band_near_com():
    t = Trial("YcbFoamBrick", 0)
    t.oracle_grasp()
    w, d = t.oracle_band_width_m, t.oracle_com_dist_m
    t.close()
    assert 0.04 < w < 0.055 and d < 0.03


def test_grasp_planner_runs_infer_first_and_uses_its_grasp():
    """W19 wiring: with a planner, INFER picks the path before the arm moves,
    and the grasp the planner returns for that path is executed."""
    from sim.battery import Battery, BatteryConfig
    from sim.decision import AlwaysLocalLight
    from sim.network import NetworkChannel, NetworkConfig
    from sim.paths import LightLocal, LightLocalConfig
    t = Trial("box_3x3x3", 0)
    asked, states = [], []
    good = t.oracle_grasp()

    def planner(path):
        asked.append(path)
        return good

    c = GraspCycle(t.world, t.robot, t.scene, GraspConfig(hold_mode="friction"),
                   battery=Battery(BatteryConfig(capacity_j=15.0, soc_initial=0.5)),
                   network=NetworkChannel(NetworkConfig(seed=42)), decision=AlwaysLocalLight(),
                   paths={"light-local": LightLocal(LightLocalConfig(seed=1))}, grasp_planner=planner)
    t.world.register_callback(rate_hz=30.0, fn=c.tick)
    t.world.register_callback(rate_hz=30.0, fn=lambda now: states.append(c.state.value))
    c.start(t.object_id)
    t.world.run_for(60.0, should_stop=c.is_done)
    seq = [s for i, s in enumerate(states) if i == 0 or s != states[i - 1]]
    delivered = c.object_in_bin_b()
    t.close()
    assert asked == ["light-local"]
    assert seq.index("infer") < seq.index("approach") < seq.index("descend")
    assert delivered
