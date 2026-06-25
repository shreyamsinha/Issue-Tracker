import os
import sys
from pathlib import Path

import yaml


def export_schema() -> None:
    # Ensure backend/ is on sys.path when run from the repo root
    backend_dir = str(Path(__file__).resolve().parents[1])
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)

    os.environ.setdefault("SECRET_KEY", "export-schema-placeholder")  # nosec B105

    try:
        from app.main import app
    except ImportError as e:
        print(f"Could not import FastAPI app: {e}")
        print("   Make sure you're running from the backend/ directory")
        sys.exit(1)

    # get openapi schema from fastapi
    schema = app.openapi()

    # resolve output path relative to repo root
    # this script lives at backend/scripts/export_openapi.py
    # api-spec/ lives at repo root
    repo_root = Path(__file__).resolve().parents[2]
    output_path = repo_root / "api-spec" / "openapi.yaml"

    # make sure api-spec/ directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # write yaml — sort_keys=False preserves FastAPI's natural ordering
    with open(output_path, "w") as f:
        yaml.dump(schema, f, allow_unicode=True, sort_keys=False)

    print(f"OpenAPI schema exported to {output_path}")


if __name__ == "__main__":
    export_schema()
