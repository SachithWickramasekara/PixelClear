from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

from flask import Blueprint, current_app, request

from ..utils.file_utils import is_allowed_extension, make_unique_upload_path, validate_image_file
from ..utils.response_utils import json_error, json_success

from ..config import Settings
from ..services.deblur_service import deblur_image
from ..services.denoise_service import denoise_image


restore_bp = Blueprint("restore", __name__)


def _get_settings() -> Settings:
    # Stored on app during create_app
    return current_app.config["PIXELCLEAR_SETTINGS"]


def _public_base_url(settings: Settings) -> str:
    if settings.public_base_url:
        return settings.public_base_url.rstrip("/")
    return request.host_url.rstrip("/")


def _output_url(settings: Settings, output_path: Path) -> str:
    filename = output_path.name
    return f"{_public_base_url(settings)}/static/outputs/{filename}"


def _output_path_value(output_path: Path) -> str:
    # Relative path is more convenient for UI/logging.
    return str(Path("static") / "outputs" / output_path.name)


def _save_upload_to_temp(settings: Settings) -> Tuple[Path, str]:
    if "image" not in request.files:
        raise ValueError("No file provided. Expect multipart field named 'image'.")

    file = request.files.get("image")
    if file is None or not file.filename:
        raise ValueError("No file provided. Expect multipart field named 'image'.")

    if not is_allowed_extension(file.filename):
        raise ValueError("Invalid file type. Expect png/jpg/jpeg/webp.")

    uploads_dir = Path(settings.uploads_dir)
    uploads_dir.mkdir(parents=True, exist_ok=True)

    upload_path = make_unique_upload_path(uploads_dir, file.filename)
    file.save(str(upload_path))
    validate_image_file(upload_path)
    return upload_path, file.filename


@restore_bp.post("/api/restore/deblur")
def restore_deblur():
    # Frontend databinding contract:
    # - Request: multipart/form-data with field name `image` (the uploaded file).
    # - Response: JSON containing `outputUrl` that the frontend can render as an <img> src.
    settings = _get_settings()
    try:
        upload_path, _ = _save_upload_to_temp(settings)

        try:
            output_path, metrics = deblur_image(
                settings=settings,
                image_path=upload_path,
                output_dir=Path(settings.outputs_dir),
                resize_to=(512, 512),
            )
        finally:
            try:
                os.remove(upload_path)
            except OSError:
                pass

        return json_success(
            "Deblurring completed",
            output_url=_output_url(settings, output_path),
            output_path=_output_path_value(output_path),
            metrics=metrics if metrics else None,
        )
    except ValueError as e:
        return json_error(str(e), status_code=400)
    except FileNotFoundError as e:
        return json_error("Model loading failure: weights file missing", status_code=500, details={"error": str(e)})
    except Exception as e:
        return json_error("Inference failure", status_code=500, details={"error": str(e)})


@restore_bp.post("/api/restore/denoise")
def restore_denoise():
    # Frontend databinding contract:
    # - Request: multipart/form-data with field name `image` (the uploaded file).
    # - Response: JSON containing `outputUrl` that the frontend can render as an <img> src.
    settings = _get_settings()
    try:
        upload_path, _ = _save_upload_to_temp(settings)

        try:
            output_path, metrics = denoise_image(
                settings=settings,
                image_path=upload_path,
                output_dir=Path(settings.outputs_dir),
            )
        finally:
            try:
                os.remove(upload_path)
            except OSError:
                pass

        return json_success(
            "Denoising completed",
            output_url=_output_url(settings, output_path),
            output_path=_output_path_value(output_path),
            metrics=metrics if metrics else None,
        )
    except ValueError as e:
        return json_error(str(e), status_code=400)
    except FileNotFoundError as e:
        return json_error("Model loading failure: weights file missing", status_code=500, details={"error": str(e)})
    except Exception as e:
        return json_error("Inference failure", status_code=500, details={"error": str(e)})

