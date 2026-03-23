from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
import torch
import torchvision.transforms as transforms
from PIL import Image

from ..config import Settings
from ..model_loaders.deblur_loader import load_deblur_model

try:
    import cv2  # type: ignore

    _CV2_AVAILABLE = True
except Exception:
    cv2 = None  # type: ignore
    _CV2_AVAILABLE = False


_MODEL_LOCK = threading.Lock()
_MODEL = None
_DEVICE = None


def _variance_of_laplacian(pil_img: Image.Image) -> float:
    if not _CV2_AVAILABLE or cv2 is None:
        raise RuntimeError("OpenCV is not available for metrics computation.")
    img = np.array(pil_img.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def _compute_deblur_percentage(input_pil: Image.Image, output_pil: Image.Image) -> Tuple[float, float, float]:
    input_score = _variance_of_laplacian(input_pil)
    output_score = _variance_of_laplacian(output_pil)
    if input_score < 1e-8:
        improvement_pct = 0.0
    else:
        improvement_pct = ((output_score - input_score) / input_score) * 100.0
    return input_score, output_score, improvement_pct


def get_deblur_model_and_device(settings: Settings):
    global _MODEL, _DEVICE
    if _MODEL is not None and _DEVICE is not None:
        return _MODEL, _DEVICE

    with _MODEL_LOCK:
        if _MODEL is None or _DEVICE is None:
            _MODEL = load_deblur_model(settings.deblur_weights_path, device_setting=settings.device)
            _DEVICE = next(_MODEL.parameters()).device
    return _MODEL, _DEVICE


@torch.no_grad()
def deblur_image(
    *,
    settings: Settings,
    image_path: Path,
    output_dir: Path,
    resize_to: Tuple[int, int] = (512, 512),
) -> Tuple[Path, Dict[str, Any]]:
    model, device = get_deblur_model_and_device(settings)
    model.eval()
    output_dir.mkdir(parents=True, exist_ok=True)

    original_img = Image.open(image_path).convert("RGB")
    resized_img = original_img.resize(resize_to, Image.BICUBIC)

    input_tensor = transforms.ToTensor()(resized_img).unsqueeze(0).to(device)

    with torch.autocast(device_type="cuda", enabled=torch.cuda.is_available()):
        output_tensor = model(input_tensor).clamp(0, 1).float()

    output_img = transforms.ToPILImage()(output_tensor.squeeze(0).cpu())

    metrics: Dict[str, Any] = {}
    try:
        input_score, output_score, improvement_pct = _compute_deblur_percentage(resized_img, output_img)
        metrics = {
            "input_sharpness_score": float(input_score),
            "output_sharpness_score": float(output_score),
            "improvement_pct": float(improvement_pct),
        }
    except Exception:
        metrics = {}
    base_name = os.path.splitext(os.path.basename(str(image_path)))[0]
    output_path = output_dir / f"{base_name}_deblurred_v7.png"
    output_img.save(output_path)
    return output_path, metrics

