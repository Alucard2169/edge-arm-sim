"""GG-CNN2 and GR-ConvNet3 in PyTorch, loaded from the released weights (P1-2, Path A).

The two architectures are copied from the original repositories, read as
text and not imported (ext/ is untrusted). The loss and training code is
left out; layer names and order are unchanged, so the state dicts load
with strict=True.

- GG-CNN2: github.com/dougsm/ggcnn @ 0c50aa76, models/ggcnn2.py.
  Copyright (c) 2018 Douglas Morrison, ACRV, QUT. BSD-3-Clause.
- GR-ConvNet3: github.com/skumra/robotic-grasping @ 183c6f68,
  inference/models/grconvnet3.py and grasp_model.py (ResidualBlock).
  Copyright (c) 2019 Sulabh Kumra, MABL, RIT. BSD-3-Clause.

Loading. GG-CNN2 ships a state dict, which is read with
torch.load(..., weights_only=True). GR-ConvNet ships only a full pickled
module, so its tensors are read with the whitelist unpickler in
sim/torchfree.py (which cannot run code) and then copied into the class
below.

    net = load_ggcnn2(); pos, cos, sin, width = net(x)   # x: (N,1,300,300)
"""

from __future__ import annotations

import os

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from sim import torchfree

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GGCNN2_STATEDICT = os.path.join(_ROOT, "ext", "ggcnn_weights", "ggcnn2_weights_cornell",
                                "epoch_50_cornell_statedict.pt")
GRCONVNET_JACQUARD_D = os.path.join(_ROOT, "ext", "robotic-grasping", "trained-models",
                                    "jacquard-d-grconvnet3-drop0-ch32", "epoch_50_iou_0.94")


class GGCNN2(nn.Module):
    def __init__(self, input_channels=1, filter_sizes=None, l3_k_size=5, dilations=None):
        super().__init__()
        if filter_sizes is None:
            filter_sizes = [16, 16, 32, 16]
        if dilations is None:
            dilations = [2, 4]
        self.features = nn.Sequential(
            nn.Conv2d(input_channels, filter_sizes[0], kernel_size=11, stride=1, padding=5, bias=True),
            nn.ReLU(inplace=True),
            nn.Conv2d(filter_sizes[0], filter_sizes[0], kernel_size=5, stride=1, padding=2, bias=True),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Conv2d(filter_sizes[0], filter_sizes[1], kernel_size=5, stride=1, padding=2, bias=True),
            nn.ReLU(inplace=True),
            nn.Conv2d(filter_sizes[1], filter_sizes[1], kernel_size=5, stride=1, padding=2, bias=True),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Conv2d(filter_sizes[1], filter_sizes[2], kernel_size=l3_k_size, dilation=dilations[0], stride=1,
                      padding=(l3_k_size // 2 * dilations[0]), bias=True),
            nn.ReLU(inplace=True),
            nn.Conv2d(filter_sizes[2], filter_sizes[2], kernel_size=l3_k_size, dilation=dilations[1], stride=1,
                      padding=(l3_k_size // 2 * dilations[1]), bias=True),
            nn.ReLU(inplace=True),
            nn.UpsamplingBilinear2d(scale_factor=2),
            nn.Conv2d(filter_sizes[2], filter_sizes[3], 3, padding=1),
            nn.ReLU(inplace=True),
            nn.UpsamplingBilinear2d(scale_factor=2),
            nn.Conv2d(filter_sizes[3], filter_sizes[3], 3, padding=1),
            nn.ReLU(inplace=True),
        )
        self.pos_output = nn.Conv2d(filter_sizes[3], 1, kernel_size=1)
        self.cos_output = nn.Conv2d(filter_sizes[3], 1, kernel_size=1)
        self.sin_output = nn.Conv2d(filter_sizes[3], 1, kernel_size=1)
        self.width_output = nn.Conv2d(filter_sizes[3], 1, kernel_size=1)

    def forward(self, x):
        x = self.features(x)
        return self.pos_output(x), self.cos_output(x), self.sin_output(x), self.width_output(x)


class ResidualBlock(nn.Module):
    def __init__(self, in_channels, out_channels, kernel_size=3):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size, padding=1)
        self.bn1 = nn.BatchNorm2d(in_channels)
        self.conv2 = nn.Conv2d(in_channels, out_channels, kernel_size, padding=1)
        self.bn2 = nn.BatchNorm2d(in_channels)

    def forward(self, x_in):
        x = F.relu(self.bn1(self.conv1(x_in)))
        x = self.bn2(self.conv2(x))
        return x + x_in


class GenerativeResnet(nn.Module):
    """GR-ConvNet3. Dropout is omitted: it is identity in eval mode, and the
    Jacquard-depth checkpoint was trained with dropout=0."""

    def __init__(self, input_channels=4, output_channels=1, channel_size=32):
        super().__init__()
        c = channel_size
        self.conv1 = nn.Conv2d(input_channels, c, kernel_size=9, stride=1, padding=4)
        self.bn1 = nn.BatchNorm2d(c)
        self.conv2 = nn.Conv2d(c, c * 2, kernel_size=4, stride=2, padding=1)
        self.bn2 = nn.BatchNorm2d(c * 2)
        self.conv3 = nn.Conv2d(c * 2, c * 4, kernel_size=4, stride=2, padding=1)
        self.bn3 = nn.BatchNorm2d(c * 4)
        self.res1 = ResidualBlock(c * 4, c * 4)
        self.res2 = ResidualBlock(c * 4, c * 4)
        self.res3 = ResidualBlock(c * 4, c * 4)
        self.res4 = ResidualBlock(c * 4, c * 4)
        self.res5 = ResidualBlock(c * 4, c * 4)
        self.conv4 = nn.ConvTranspose2d(c * 4, c * 2, kernel_size=4, stride=2, padding=1, output_padding=1)
        self.bn4 = nn.BatchNorm2d(c * 2)
        self.conv5 = nn.ConvTranspose2d(c * 2, c, kernel_size=4, stride=2, padding=2, output_padding=1)
        self.bn5 = nn.BatchNorm2d(c)
        self.conv6 = nn.ConvTranspose2d(c, c, kernel_size=9, stride=1, padding=4)
        self.pos_output = nn.Conv2d(c, output_channels, kernel_size=2)
        self.cos_output = nn.Conv2d(c, output_channels, kernel_size=2)
        self.sin_output = nn.Conv2d(c, output_channels, kernel_size=2)
        self.width_output = nn.Conv2d(c, output_channels, kernel_size=2)

    def forward(self, x_in):
        x = F.relu(self.bn1(self.conv1(x_in)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        x = self.res5(self.res4(self.res3(self.res2(self.res1(x)))))
        x = F.relu(self.bn4(self.conv4(x)))
        x = F.relu(self.bn5(self.conv5(x)))
        x = self.conv6(x)
        return self.pos_output(x), self.cos_output(x), self.sin_output(x), self.width_output(x)


def load_ggcnn2(path: str = GGCNN2_STATEDICT) -> GGCNN2:
    net = GGCNN2()
    net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True), strict=True)
    return net.eval()


def load_grconvnet(path: str = GRCONVNET_JACQUARD_D) -> GenerativeResnet:
    arrays = torchfree.params(torchfree.load(path))
    in_ch = arrays["conv1.weight"].shape[1]
    ch = arrays["conv1.weight"].shape[0]
    net = GenerativeResnet(input_channels=in_ch, channel_size=ch)
    sd = {k: torch.from_numpy(np.ascontiguousarray(v)) for k, v in arrays.items()}
    net.load_state_dict(sd, strict=True)
    return net.eval()
