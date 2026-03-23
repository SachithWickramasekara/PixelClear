from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
import torch
from PIL import Image

from ..config import Settings
from ..model_loaders.denoise_loader import load_denoise_model


_MODEL_LOCK = threading.Lock()
_MODEL = None
_DEVICE = None


def load_image_rgb(path: Path) -> np.ndarray:
    img = Image.open(path).convert("RGB")
    return np.array(img).astype(np.float32) / 255.0


def image_to_tensor(img: np.ndarray) -> torch.Tensor:
    return torch.from_numpy(img.transpose(2, 0, 1)).float()


def save_image_from_array(img_array: np.ndarray, save_path: Path) -> None:
    img_uint8 = (np.clip(img_array, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(img_uint8).save(save_path)


def get_denoise_model_and_device(settings: Settings):
    global _MODEL, _DEVICE
    if _MODEL is not None and _DEVICE is not None:
        return _MODEL, _DEVICE

    with _MODEL_LOCK:
        if _MODEL is None or _DEVICE is None:
            _MODEL = load_denoise_model(settings.denoise_weights_path, device_setting=settings.device)
            _DEVICE = next(_MODEL.parameters()).device
    return _MODEL, _DEVICE


@torch.no_grad()
def denoise_image(
    *,
    settings: Settings,
    image_path: Path,
    output_dir: Path,
) -> Tuple[Path, Dict[str, Any]]:
    model, device = get_denoise_model_and_device(settings)
    model.eval()
    output_dir.mkdir(parents=True, exist_ok=True)

    img = load_image_rgb(image_path)
    img_tensor = image_to_tensor(img).unsqueeze(0).to(device)

    with torch.autocast(device_type="cuda", enabled=torch.cuda.is_available()):
        output_tensor = model(img_tensor).float()

    output_img = output_tensor.squeeze(0).cpu().numpy().transpose(1, 2, 0)
    output_img = np.clip(output_img, 0, 1)

    base_name = os.path.splitext(os.path.basename(str(image_path)))[0]
    output_path = output_dir / f"{base_name}_denoised.png"
    save_image_from_array(output_img, output_path)

    return output_path, {}

