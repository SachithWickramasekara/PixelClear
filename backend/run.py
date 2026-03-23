from __future__ import annotations

from app import create_app


app = create_app()


if __name__ == "__main__":
    # PORT/host can be set via env vars, e.g. PORT=5000.
    app.run(host="0.0.0.0", port=int(__import__("os").environ.get("PORT", "5000")), debug=False)

