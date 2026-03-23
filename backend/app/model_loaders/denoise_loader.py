from __future__ import annotations

from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F


class ImprovedResidualBlock(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)
        self.norm1 = nn.InstanceNorm2d(channels, affine=True)
        self.act = nn.LeakyReLU(0.2, inplace=True)
        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)
        self.norm2 = nn.InstanceNorm2d(channels, affine=True)

    def forward(self, x):
        out = self.act(self.norm1(self.conv1(x)))
        out = self.norm2(self.conv2(out))
        return out + x


class SEBlock(nn.Module):
    def __init__(self, channels, reduction=8):
        super().__init__()
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Sequential(
            nn.Linear(channels, max(channels // reduction, 4)),
            nn.ReLU(inplace=True),
            nn.Linear(max(channels // reduction, 4), channels),
            nn.Sigmoid(),
        )

    def forward(self, x):
        w = self.pool(x).flatten(1)
        w = self.fc(w).view(-1, x.size(1), 1, 1)
        return x * w


class LightweightResidualDenoiser(nn.Module):
    """
    Flat residual denoiser.
    """

    def __init__(self, in_channels=3, features=48, num_blocks=8):
        super().__init__()

        self.entry = nn.Sequential(
            nn.Conv2d(in_channels, features, kernel_size=3, padding=1, bias=True),
            nn.LeakyReLU(0.2, inplace=True),
        )

        self.res_blocks = nn.Sequential(*[ImprovedResidualBlock(features) for _ in range(num_blocks)])
        self.attention = SEBlock(features, reduction=8)

        self.feature_fusion = nn.Conv2d(features, features, kernel_size=3, padding=1, bias=True)
        self.exit = nn.Conv2d(features, in_channels, kernel_size=3, padding=1, bias=True)

        nn.init.zeros_(self.exit.weight)
        nn.init.zeros_(self.exit.bias)

    def forward(self, x):
        feat = self.entry(x)
        feat = self.res_blocks(feat)
        feat = self.attention(feat)
        feat = self.feature_fusion(feat)
        predicted_noise = self.exit(feat)
        return torch.clamp(x - predicted_noise, 0.0, 1.0)


def resolve_device(device_setting: str) -> torch.device:
    setting = (device_setting or "auto").strip().lower()
    if setting in {"cuda", "gpu"}:
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if setting in {"cpu"}:
        return torch.device("cpu")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def load_denoise_model(
    weights_path: Path,
    *,
    device_setting: str = "auto",
) -> LightweightResidualDenoiser:
    if not weights_path.exists():
        raise FileNotFoundError(f"Denoising weights not found: {weights_path}")

    device = resolve_device(device_setting)

    model = LightweightResidualDenoiser(in_channels=3, features=48, num_blocks=8).to(device)
    model.eval()

    checkpoint = torch.load(str(weights_path), map_location=device)
    if not isinstance(checkpoint, dict) or "model_state_dict" not in checkpoint:
        raise RuntimeError("Invalid denoise checkpoint format (expected dict with model_state_dict).")

    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    model.eval()
    return model

