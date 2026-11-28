"""Fixed overhead camera over bin A, network pre/post-processing, and
pixel-to-world grasp conversion (P1-2, step 4.2).

Camera [choice, owner 2026-11-28: fixed over bin A, not wrist]. Same pose
as scripts/p11_ycb_scene.py::render(): eye 0.6 m above the bin-A centre,
looking straight down, image "up" = world +x, vertical FOV 40 degrees,
300x300, near 0.1 m, far 2.0 m. Intrinsics follow from the FOV:
f = (300/2) / tan(20 deg) = 412.1 px [calc], principal point at the image
centre. At 0.6 m one pixel is about 1.46 mm [calc].

Preprocessing follows the training code of each network, read as text:
- GG-CNN2 (ggcnn @0c50aa76, utils/dataset_processing/image.py):
  DepthImage.inpaint() with OpenCV Navier-Stokes on missing (0) pixels,
  then DepthImage.normalise(): subtract the mean, clip to [-1, 1]. 300x300.
- GR-ConvNet Jacquard-depth (robotic-grasping @183c6f68,
  utils/data/jacquard_data.py::get_depth): DepthImage.normalise() on the
  metric depth, then skimage resize of the whole image to 224x224.
  Note: the repository's inference wrapper utils/data/camera_data.py
  uses the base Image.normalise() (divide by 255), which is meant for
  8-bit images; the training path is followed here.
Post-processing is the one in both repositories (post_process_output):
angle = atan2(sin, cos)/2, width = output * 150 px, skimage Gaussian
sigma 2 on quality and angle and sigma 1 on width; grasp = argmax quality.

Angle convention (grasp.py in both repositories): angle a is measured
from the image column axis towards image "up"; the fingers close along
(col, row) = (cos a, -sin a), over a length of width pixels.

Depth noise [choice]: synthetic depth is exact, and both networks were
trained on real sensor depth. noisy_depth() adds 1 mm white noise, 1 mm
spatially correlated noise (Gaussian-filtered, sigma 4 px), and drops
0.5% of pixels to 0 (missing), which inpainting then fills, as on a
real sensor. These magnitudes are a choice, not taken from a paper.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
import pybullet as p

GGCNN_SIZE = 300
GRCONVNET_SIZE = 224
WIDTH_SCALE_PX = 150.0


@dataclass
class OverheadCamera:
    center_xy: tuple[float, float]
    height: float = 0.6
    fov_deg: float = 40.0
    size: int = 300
    near: float = 0.1
    far: float = 2.0

    @property
    def focal_px(self) -> float:
        return (self.size / 2.0) / np.tan(np.radians(self.fov_deg) / 2.0)

    def intrinsics(self) -> dict:
        f = self.focal_px
        return {"width": self.size, "height": self.size, "fx": f, "fy": f,
                "cx": self.size / 2.0, "cy": self.size / 2.0, "fov_deg_vertical": self.fov_deg,
                "eye_height_m": self.height, "near_m": self.near, "far_m": self.far}

    def view_matrix(self):
        cx, cy = self.center_xy
        return p.computeViewMatrix([cx, cy, self.height], [cx, cy, 0.0], [1, 0, 0])

    def render(self, client_id: int) -> tuple[np.ndarray, np.ndarray]:
        """RGB (uint8, HxWx3) and depth along the optical axis (metres)."""
        proj = p.computeProjectionMatrixFOV(fov=self.fov_deg, aspect=1.0, nearVal=self.near, farVal=self.far)
        _, _, rgb, buf, _ = p.getCameraImage(self.size, self.size, self.view_matrix(), proj,
                                             renderer=p.ER_TINY_RENDERER, physicsClientId=client_id)
        rgb = np.reshape(rgb, (self.size, self.size, 4))[:, :, :3].astype(np.uint8)
        d = np.reshape(buf, (self.size, self.size))
        depth = self.far * self.near / (self.far - (self.far - self.near) * d)
        return rgb, depth.astype(np.float64)

    def segmentation(self, client_id: int) -> np.ndarray:
        """Body unique id seen at each pixel (-1 = nothing)."""
        proj = p.computeProjectionMatrixFOV(fov=self.fov_deg, aspect=1.0, nearVal=self.near, farVal=self.far)
        _, _, _, _, seg = p.getCameraImage(self.size, self.size, self.view_matrix(), proj,
                                           renderer=p.ER_TINY_RENDERER, physicsClientId=client_id)
        seg = np.reshape(seg, (self.size, self.size)).astype(np.int64)
        return np.where(seg >= 0, seg & ((1 << 24) - 1), -1)

    def pixel_to_world(self, row: float, col: float, depth_m: float) -> np.ndarray:
        """World point seen at pixel (row, col) with optical-axis depth depth_m."""
        f = self.focal_px
        x_cam = (col + 0.5 - self.size / 2.0) * depth_m / f      # image right
        y_cam = -(row + 0.5 - self.size / 2.0) * depth_m / f     # image up
        p_cam = np.array([x_cam, y_cam, -depth_m, 1.0])          # OpenGL camera frame
        view = np.array(self.view_matrix()).reshape(4, 4, order="F")
        return (np.linalg.inv(view) @ p_cam)[:3]

    def deproject(self, depth_m: np.ndarray) -> np.ndarray:
        """World point of every pixel, (H, W, 3)."""
        f = self.focal_px
        rows, cols = np.indices(depth_m.shape, dtype=np.float64)
        x = (cols + 0.5 - self.size / 2.0) * depth_m / f
        y = -(rows + 0.5 - self.size / 2.0) * depth_m / f
        pts = np.stack([x, y, -depth_m, np.ones_like(depth_m)], axis=-1)
        view = np.array(self.view_matrix()).reshape(4, 4, order="F")
        return (pts @ np.linalg.inv(view).T)[..., :3]


def mask_to_bin(depth_m: np.ndarray, cam: OverheadCamera, bin_spec, margin_m: float = 0.005) -> np.ndarray:
    """Known-workspace mask [choice]: pixels whose world point lies outside
    the bin's inner footprint, shrunk by margin_m (that is, the walls and
    anything beyond them), are set to the depth of the bin floor. Without
    it GG-CNN2 grasps the 15 cm walls, which nothing in its Cornell
    training images resembles. Apply to the clean render (the bin pose is
    known), before noisy_depth()."""
    pts = cam.deproject(depth_m)
    cx, cy = bin_spec.center_xy
    L, W, _ = bin_spec.inner_size
    outside = ((np.abs(pts[..., 0] - cx) > L / 2 - margin_m)
               | (np.abs(pts[..., 1] - cy) > W / 2 - margin_m))
    out = depth_m.copy()
    out[outside] = cam.height - bin_spec.wall_thickness
    return out


def noisy_depth(depth: np.ndarray, rng: np.random.Generator, white_m=0.001, corr_m=0.001,
                corr_sigma_px=4.0, dropout=0.005) -> np.ndarray:
    from scipy.ndimage import gaussian_filter
    smooth = gaussian_filter(rng.standard_normal(depth.shape), corr_sigma_px)
    smooth *= corr_m / max(smooth.std(), 1e-12)
    out = depth + white_m * rng.standard_normal(depth.shape) + smooth
    out[rng.random(depth.shape) < dropout] = 0.0
    return out


def inpaint(depth: np.ndarray, missing_value: float = 0.0) -> np.ndarray:
    """DepthImage.inpaint() from GG-CNN: 1-px reflected border, scale into
    [-1, 1], OpenCV Navier-Stokes inpainting of missing pixels, undo."""
    import cv2
    img = cv2.copyMakeBorder(depth.astype(np.float32), 1, 1, 1, 1, cv2.BORDER_DEFAULT)
    mask = (img == missing_value).astype(np.uint8)
    scale = np.abs(img).max()
    img = cv2.inpaint(img / scale, mask, 1, cv2.INPAINT_NS)
    return img[1:-1, 1:-1].astype(np.float64) * scale


def normalise(depth: np.ndarray) -> np.ndarray:
    """DepthImage.normalise(): subtract the mean, clip to [-1, 1]."""
    return np.clip(depth - depth.mean(), -1.0, 1.0)


CROP_OFFSET = (GGCNN_SIZE - GRCONVNET_SIZE) // 2      # 38 px


def network_input(depth_inpainted: np.ndarray, model: str, input_mode: str = "resize") -> np.ndarray:
    """(H, W) float32 array the network sees, for model 'ggcnn2' or 'grconvnet'.
    input_mode "crop" (GR-ConvNet only, P1-2 post-hoc): normalise the central
    224x224 crop instead of resizing the whole frame, as the repository's
    camera wrapper (utils/data/camera_data.py) does."""
    if model == "grconvnet" and input_mode == "crop":
        o = CROP_OFFSET
        return normalise(depth_inpainted[o:o + GRCONVNET_SIZE, o:o + GRCONVNET_SIZE]).astype(np.float32)
    x = normalise(depth_inpainted)
    if model == "ggcnn2":
        assert x.shape == (GGCNN_SIZE, GGCNN_SIZE), x.shape
        return x.astype(np.float32)
    if model == "grconvnet":
        from skimage.transform import resize
        return resize(x, (GRCONVNET_SIZE, GRCONVNET_SIZE), preserve_range=True).astype(np.float32)
    raise ValueError(model)


@dataclass
class PixelGrasp:
    row: float          # in the 300x300 camera image
    col: float
    angle: float        # rad, repository convention (see module docstring)
    width_px: float     # in the 300x300 camera image
    quality: float      # smoothed quality at the argmax
    infer_s: float      # forward pass wall time on this machine (not a Jetson)


def post_process(q, cos, sin, width):
    from skimage.filters import gaussian
    ang = np.arctan2(sin, cos) / 2.0
    return (gaussian(q, 2.0, preserve_range=True), gaussian(ang, 2.0, preserve_range=True),
            gaussian(width * WIDTH_SCALE_PX, 1.0, preserve_range=True))


def predict(net, x: np.ndarray, image_size: int = GGCNN_SIZE, crop_offset: int | None = None,
            width_ok=None) -> tuple[PixelGrasp, tuple]:
    """Run the network on its input x and return the best grasp, mapped back
    to the image_size camera frame, plus the smoothed (q, angle, width) maps.
    crop_offset: x is a crop starting at this pixel (no rescaling).
    width_ok (P1-2 post-hoc): callable (width_px map in camera pixels, rows,
    cols) -> bool mask; the argmax is taken over allowed pixels only, or
    over all pixels if none is allowed."""
    import torch
    t = torch.from_numpy(x)[None, None]
    with torch.no_grad():
        t0 = time.perf_counter()
        outs = net(t)
        dt = time.perf_counter() - t0
    q, ang, w = post_process(*(o[0, 0].numpy().astype(np.float64) for o in outs))
    rr, cc = np.indices(q.shape, dtype=np.float64)
    if crop_offset is not None:
        s, rows, cols = 1.0, rr + crop_offset, cc + crop_offset
    else:
        # Pixel centres scale about the image centre: (i + 0.5) * s - 0.5.
        s = image_size / q.shape[0]
        rows, cols = (rr + 0.5) * s - 0.5, (cc + 0.5) * s - 0.5
    score = q
    if width_ok is not None:
        ok = width_ok(w * s, rows, cols)
        if ok.any():
            score = np.where(ok, q, -np.inf)
    i, j = np.unravel_index(int(np.argmax(score)), q.shape)
    g = PixelGrasp(row=float(rows[i, j]), col=float(cols[i, j]), angle=float(ang[i, j]),
                   width_px=float(w[i, j]) * s, quality=float(q[i, j]), infer_s=dt)
    return g, (q, ang, w)


@dataclass
class WorldGrasp:
    position: np.ndarray   # surface point under the grasp centre (world, m)
    yaw: float             # world yaw of the finger-closing axis (rad)
    width_m: float         # predicted opening (m)


def to_world(g: PixelGrasp, depth_m: np.ndarray, cam: OverheadCamera) -> WorldGrasp:
    """Grasp centre on the sensed surface, closing axis and opening in world units."""
    r = int(round(np.clip(g.row, 0, cam.size - 1)))
    c = int(round(np.clip(g.col, 0, cam.size - 1)))
    z = float(depth_m[r, c])
    centre = cam.pixel_to_world(g.row, g.col, z)
    half = g.width_px / 2.0
    dc, dr = np.cos(g.angle) * half, -np.sin(g.angle) * half
    a = cam.pixel_to_world(g.row - dr, g.col - dc, z)
    b = cam.pixel_to_world(g.row + dr, g.col + dc, z)
    axis = b - a
    return WorldGrasp(position=centre, yaw=float(np.arctan2(axis[1], axis[0])),
                      width_m=float(np.linalg.norm(axis[:2])))
