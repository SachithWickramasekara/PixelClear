from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from flask import Flask
from flask_cors import CORS

from .config import Settings


def create_app(settings: Optional[Settings] = None) -> Flask:
    if settings is None:
        settings = Settings.from_env()

    backend_root = settings.project_root / "backend"
    static_dir = backend_root / "static"

    app = Flask(
        __name__,
        static_folder=str(static_dir),
        static_url_path="/static",
    )

    CORS(
        app,
        resources={
            r"/api/*": {"origins": settings.cors_origins},
            r"/static/*": {"origins": settings.cors_origins},
        },
    )

    # Ensure directories exist for uploaded inputs and outputs.
    uploads_dir = Path(settings.uploads_dir)
    outputs_dir = Path(settings.outputs_dir)
    uploads_dir.mkdir(parents=True, exist_ok=True)
    outputs_dir.mkdir(parents=True, exist_ok=True)

    # Attach settings for easy access in routes/services.
    app.config["PIXELCLEAR_SETTINGS"] = settings

    from .routes.restore_routes import restore_bp

    app.register_blueprint(restore_bp)
    return app

