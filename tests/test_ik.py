"""IK fingertip accuracy, headless PyBullet (P1-0, W28)."""

import numpy as np
import pytest

pytest.importorskip("pybullet")

from sim.agv import AGVConfig, Waypoint
from sim.arm import ArmConfig
from sim.grasp import GraspConfig, GraspCycle
from sim.robot import Robot, RobotConfig
from sim.scene import Scene, SceneConfig
from sim.world import World, WorldConfig


@pytest.fixture(scope="module")
def setup():
    world = World(WorldConfig(gui=False))
    world.reset()
    sc = SceneConfig()
    cfg = RobotConfig(
        agv=AGVConfig(cruise_speed=0.5, waypoints=(
            Waypoint(xy=(1.0, 0.0), dwell_s=1e9, face_xy=sc.bin_a.center_xy),
            Waypoint(xy=(-1.0, 0.0), dwell_s=1e9, face_xy=sc.bin_b.center_xy),
        )),
        arm=ArmConfig(with_gripper=True),
    )
    robot = Robot(world, cfg)
    robot.reset()
    scene = Scene(world, sc)
    scene.reset()
    return world, robot, scene


# Fingertip targets around bin A at the heights the FSM uses
# (approach 0.20-0.21 m, grasp ~0.05 m, lift 0.26 m), including the
# near-base positions where a forced vertical tool fails.
TARGETS = [(x, y, z) for x in (1.37, 1.45, 1.53, 1.59) for y in (-0.1, 0.0, 0.05) for z in (0.05, 0.21, 0.26)]


def _errors(setup, cfg):
    world, robot, scene = setup
    g = GraspCycle(world, robot, scene, cfg)
    errs = []
    for t in TARGETS:
        q, _ = g.solve_tip_ik(np.array(t))
        errs.append(np.linalg.norm(g._tip_for(q) - np.array(t)) * 1000)
    return np.array(errs)


def test_tip_correction_meets_5mm(setup):
    e = _errors(setup, GraspConfig())
    assert np.median(e) < 5.0
    assert e.max() < 10.0


def test_uncorrected_ik_was_off_by_centimetres(setup):
    """Documents W28: without the correction the tip misses by > 1 cm."""
    e = _errors(setup, GraspConfig(ik_tip_correction_iters=0))
    assert np.median(e) > 10.0
