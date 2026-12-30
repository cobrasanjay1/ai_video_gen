"""One-command bootstrap. The environment stays inside the clone."""
from pathlib import Path
import os
import subprocess
import sys
import venv

root = Path(__file__).resolve().parent
env = root / ".venv"
python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if "--local" in sys.argv[1:]:
    if not python.exists():
        sys.exit("Offline environment missing. Run python setup_local.py once online.")
    sys.exit(subprocess.call([str(python),str(root/"video.py"),*sys.argv[1:]]))
if not python.exists():
    venv.create(env, with_pip=True)
requirements = root / "requirements.txt"
marker = env / "installed-requirements.txt"
if not marker.exists() or marker.read_bytes() != requirements.read_bytes():
    subprocess.run([str(python), "-m", "pip", "install", "-r", str(requirements)], check=True)
    subprocess.run([str(python), "-m", "playwright", "install", "--only-shell", "chromium"], check=True)
    marker.write_bytes(requirements.read_bytes())
sys.exit(subprocess.call([str(python), str(root/"video.py"), *sys.argv[1:]]))
