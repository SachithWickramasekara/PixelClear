from __future__ import annotations

from typing import Any, Dict, Optional

from flask import Response, jsonify


def json_success(
    message: str,
    *,
    output_url: Optional[str] = None,
    output_path: Optional[str] = None,
    metrics: Optional[Dict[str, Any]] = None,
    status_code: int = 200,
) -> Response:
    payload: Dict[str, Any] = {
        "success": True,
        "message": message,
    }
    if output_url is not None:
        payload["outputUrl"] = output_url
    if output_path is not None:
        payload["outputPath"] = output_path
    if metrics is not None:
        payload["metrics"] = metrics
    return jsonify(payload), status_code


def json_error(message: str, *, status_code: int = 400, details: Optional[Dict[str, Any]] = None) -> Response:
    payload: Dict[str, Any] = {
        "success": False,
        "message": message,
    }
    if details:
        payload["details"] = details
    return jsonify(payload), status_code

