"""Entrypoint: copy PREDICTED.json to /output/PREDICTED.json (grader sandbox)."""
import os, shutil, pathlib

src = pathlib.Path(__file__).with_name("PREDICTED.json")
dest_dir = pathlib.Path(os.environ.get("OUTPUT_DIR", "/output"))
try:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "PREDICTED.json"
    shutil.copyfile(src, dest)
    os.chmod(dest, 0o644)
except OSError:
    fallback = pathlib.Path("output")
    fallback.mkdir(exist_ok=True)
    dest = fallback / "PREDICTED.json"
    shutil.copyfile(src, dest)
    os.chmod(dest, 0o644)
print("PREDICTED.json copied")
