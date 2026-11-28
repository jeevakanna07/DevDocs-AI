#!/bin/bash
set -e

DB_DIR="${CHROMA_DB_PATH:-/tmp/vector_db_v4}"
ZIP_PATH="/tmp/vector_db_v4.zip"

if [ ! -f "$DB_DIR/chroma.sqlite3" ]; then
    echo "Downloading Chroma database..."

    python - <<'PY'
from urllib.request import urlopen
from pathlib import Path
import shutil
import zipfile

url = "https://github.com/jeevakanna07/DevDocs-AI/releases/download/db-v1/vector_db_v4.zip"
zip_path = Path("/tmp/vector_db_v4.zip")
db_path = Path("/tmp/vector_db_v4")

with urlopen(url, timeout=180) as response:
    with open(zip_path, "wb") as output:
        shutil.copyfileobj(response, output)

print("Download complete. Extracting database...")

db_path.mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(zip_path, "r") as archive:
    archive.extractall(db_path)

zip_path.unlink()

print("Database extracted:", (db_path / "chroma.sqlite3").exists())
PY
fi

export CHROMA_DB_PATH="$DB_DIR"

echo "Starting DevDocs AI API..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-10000}"
