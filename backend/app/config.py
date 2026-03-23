import os
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


def _parse_origins(value: Optional[str]) -> List[str]:
    if not value:
        return ["*"]
    parts = [p.strip() for p in value.split(",") if p.strip()]
    return parts or ["*"]


@dataclass(frozen=True)
class Settings:
    project_root: Path

    # Storage
    uploads_dir: Path
    outputs_dir: Path

    # Models
    model_dir: Path
    deblur_weights_path: Path
    denoise_weights_path: Path

    # Runtime
    device: str

    # CORS + public URL
    cors_origins: List[str]
    public_base_url: Optional[str]

    @staticmethod
    def from_env() -> "Settings":
        project_root = Path(__file__).resolve().parents[2]
        backend_root = project_root / "backend"

        static_dir = backend_root / "static"
        uploads_dir = Path(os.environ.get("UPLOADS_DIR", static_dir / "uploads"))
        outputs_dir = Path(os.environ.get("OUTPUTS_DIR", static_dir / "outputs"))

        # Default weight locations from your spec, with fallback to current repo layout.
        model_dir = Path(os.environ.get("MODEL_DIR", backend_root / "model"))

        deblur_weights_default_spec = project_root / "model" / "deblurring" / "unet_residual_v7_best.pth"
        denoise_weights_default_spec = project_root / "model" / "denoising" / "proposed_denoiser_best.pth"

        deblur_weights_default_repo = backend_root / "model" / "unet_residual_v7_best.pth"
        denoise_weights_default_repo = backend_root / "model" / "proposed_denoiser_best.pth"

        deblur_weights_path = Path(
            os.environ.get("DEBLUR_WEIGHTS_PATH", str(deblur_weights_default_spec))
        )
        denoise_weights_path = Path(
            os.environ.get("DENOISE_WEIGHTS_PATH", str(denoise_weights_default_spec))
        )

        # Fallbacks if the spec paths aren't present in this workspace.
        if not deblur_weights_path.exists() and deblur_weights_default_repo.exists():
            deblur_weights_path = deblur_weights_default_repo
        if not denoise_weights_path.exists() and denoise_weights_default_repo.exists():
            denoise_weights_path = denoise_weights_default_repo

        cors_origins = _parse_origins(os.environ.get("CORS_ORIGINS"))
        public_base_url = os.environ.get("PUBLIC_BASE_URL")  # e.g. http://localhost:5000

        # "auto" is resolved inside services (cuda if available).
        device = os.environ.get("DEVICE", "auto").strip().lower()

        return Settings(
            project_root=project_root,
            uploads_dir=uploads_dir,
            outputs_dir=outputs_dir,
            model_dir=model_dir,
            deblur_weights_path=deblur_weights_path,
            denoise_weights_path=denoise_weights_path,
            device=device,
            cors_origins=cors_origins,
            public_base_url=public_base_url,
        )

