"""Entrypoint: copy PREDICTED.json to /output/PREDICTED.json (grader sandbox)."""
import os, shutil, pathlib

src = pathlib.Path(__file__).with_name("PREDICTED.json")
dest_dir = pathlib.Path(os.environ.get("OUTPUT_DIR", "/output"))
try:
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest_dir / "PREDICTED.json")
except OSError:
    fallback = pathlib.Path("output")
    fallback.mkdir(exist_ok=True)
    shutil.copyfile(src, fallback / "PREDICTED.json")
print("PREDICTED.json copied")
