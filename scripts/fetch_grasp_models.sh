#!/usr/bin/env bash
# Fetch GG-CNN and GR-ConvNet code and weights for P1-2 into ext/ (gitignored).
# Both BSD-3. Pinned to the commits inspected on 2026-11-28.
# Treat as untrusted: do not run their scripts or tests; load weights with
# torch.load(weights_only=True) or sim/torchfree.py.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p ext
[ -d ext/ggcnn ] || git clone https://github.com/dougsm/ggcnn ext/ggcnn
git -C ext/ggcnn checkout 0c50aa7600e8a30d44c5c85cebd6e3394a81f30e
[ -d ext/robotic-grasping ] || GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/skumra/robotic-grasping ext/robotic-grasping
git -C ext/robotic-grasping checkout 183c6f68c44c1c7ff0f07707e2db6fcfd6840d2d
mkdir -p ext/ggcnn_weights
for z in ggcnn_weights_cornell ggcnn2_weights_cornell; do
  [ -f "ext/ggcnn_weights/$z.zip" ] || curl -sSL -o "ext/ggcnn_weights/$z.zip" "https://github.com/dougsm/ggcnn/releases/download/v0.1/$z.zip"
  unzip -q -o "ext/ggcnn_weights/$z.zip" -d ext/ggcnn_weights
done
sha256sum ext/ggcnn_weights/*.zip ext/robotic-grasping/trained-models/*/epoch_* | tee ext/grasp_model_hashes.txt
