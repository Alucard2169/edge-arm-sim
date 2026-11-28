"""Depth image compression for the offload path (P1-2 step 4.4).

The robot sends its (inpainted) 300x300 depth frame to the edge, which
decodes it and runs GR-ConvNet. Two codecs [choice, from
docs/HANDOVER_P1-2.md 4.4]:

- png16: depth in millimetres as uint16 PNG. Lossless apart from the
  1 mm quantisation.
- jpeg<q>: depth mapped linearly from the frame's own [min, max] to 8 bits,
  JPEG at quality q. The two floats (min, max) travel with the image and
  are counted in the encoded size (8 bytes).

encode() returns the bytes that would go on the link, so len() updates
frame_bits for the offload model.
"""

from __future__ import annotations

import numpy as np


def encode(depth_m: np.ndarray, codec: str) -> bytes:
    import cv2
    if codec == "png16":
        mm = np.clip(np.round(depth_m * 1000.0), 0, 65535).astype(np.uint16)
        ok, buf = cv2.imencode(".png", mm)
        assert ok
        return buf.tobytes()
    if codec.startswith("jpeg"):
        q = int(codec[4:])
        lo, hi = float(depth_m.min()), float(depth_m.max())
        span = max(hi - lo, 1e-6)
        u8 = np.clip(np.round((depth_m - lo) / span * 255.0), 0, 255).astype(np.uint8)
        ok, buf = cv2.imencode(".jpg", u8, [cv2.IMWRITE_JPEG_QUALITY, q])
        assert ok
        return np.array([lo, hi], dtype=np.float32).tobytes() + buf.tobytes()
    raise ValueError(codec)


def decode(data: bytes, codec: str) -> np.ndarray:
    import cv2
    if codec == "png16":
        mm = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_UNCHANGED)
        return mm.astype(np.float64) / 1000.0
    if codec.startswith("jpeg"):
        lo, hi = np.frombuffer(data[:8], dtype=np.float32).astype(np.float64)
        u8 = cv2.imdecode(np.frombuffer(data[8:], np.uint8), cv2.IMREAD_GRAYSCALE)
        return lo + u8.astype(np.float64) / 255.0 * max(hi - lo, 1e-6)
    raise ValueError(codec)


def roundtrip(depth_m: np.ndarray, codec: str | None) -> tuple[np.ndarray, int]:
    """(decoded depth, encoded bytes); codec None = raw float32 frame."""
    if codec is None:
        return depth_m, depth_m.size * 4
    data = encode(depth_m, codec)
    return decode(data, codec), len(data)
