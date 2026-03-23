from __future__ import annotations

import uuid
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def is_allowed_extension(filename: str, allowed: Optional[Sequence[str]] = None) -> bool:
    if not filename:
        return False
    ext = Path(filename).suffix.lower()
    allowed_set = set(allowed) if allowed is not None else ALLOWED_EXTENSIONS
    return ext in allowed_set


def validate_image_file(path: Path) -> None:
    try:
        with Image.open(path) as img:
            img.verify()
    except (UnidentifiedImageError, OSError) as e:
        raise ValueError("Invalid image file") from e


def make_unique_upload_path(upload_dir: Path, original_filename: str, *, suffix_override: Optional[str] = None) -> Path:
    original_filename = original_filename or "upload"
    safe_name = secure_filename(original_filename)
    ext = Path(safe_name).suffix
    if suffix_override:
        ext = suffix_override
    final_name = f"{uuid.uuid4().hex}{ext}"
    return upload_dir / final_name

