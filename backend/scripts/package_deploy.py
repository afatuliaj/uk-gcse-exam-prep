"""Create a source-only Railway upload directory, excluding credentials and runtime data."""
import shutil
import uuid
from pathlib import Path

root = Path(__file__).resolve().parents[2]
target = root / ".deploy" / uuid.uuid4().hex
target.mkdir(parents=True)
for name in ("Dockerfile", "railway.json", ".dockerignore"):
    shutil.copy2(root / name, target / name)
for area, files, directories in [
    ("backend", ["requirements.txt", "main.py", "config.py", "db.py", "ids.py", "auth.py", "utils.py"], ["models", "routers", "services", "data"]),
    ("frontend", ["package.json", "app.json", "babel.config.js", "metro.config.js", "tsconfig.json", "expo-env.d.ts"], ["app", "src", "assets"]),
]:
    (target / area).mkdir()
    for name in files:
        source = root / area / name
        if source.exists():
            shutil.copy2(source, target / area / name)
    for name in directories:
        shutil.copytree(root / area / name, target / area / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "marking", ".env", ".env.*"))
print(target)
