#!/usr/bin/env bash
# Fetch YCB object models for PyBullet (W15, P1-1) into ext/ (gitignored).
# Source: https://github.com/eleramp/pybullet-object-models (LGPL-2.1), pinned commit.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p ext
if [ ! -d ext/pybullet-object-models ]; then
  git clone https://github.com/eleramp/pybullet-object-models ext/pybullet-object-models
fi
git -C ext/pybullet-object-models checkout 57cc4007607f6bcbb0a5364ccab7636faf7a91e4
echo "YCB models in ext/pybullet-object-models/pybullet_object_models/ycb_objects"
