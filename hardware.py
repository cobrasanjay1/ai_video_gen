"""Offline model policy. Standard library only, including before venv setup."""
from dataclasses import dataclass
import os
from pathlib import Path
import platform
import shutil
import subprocess as sp


@dataclass(frozen=True)
class Hardware:
    ram: float
    vram: float
    disk: float

    def __str__(self):
        return (f"{self.ram:.1f} GiB RAM, {self.vram:.1f} GiB detected dedicated VRAM, "
                f"{self.disk:.1f} GiB free on model drive")


@dataclass(frozen=True)
class Tier:
    name: str
    gb: float
    gpu: int
    ram: int
    cpu_ram: int
    hybrid: tuple = ()

    def fits(self, hw):
        # Allow for firmware reservations and manufacturer rounding.
        ram = round(hw.ram)
        gpu = round(hw.vram)
        return (ram >= self.cpu_ram or (gpu >= self.gpu and ram >= self.ram)
                or any(gpu >= g and ram >= r for g,r in self.hybrid))


# Ordered preference for short visual planning, not a benchmark leaderboard.
# Columns: Ollama tag, approximate download GB, GPU GiB, host GiB, RAM-only GiB.
BASE = "qwen2.5vl:3b"
TEXT = "qwen3:1.7b"
TIERS = (
    Tier("qwen3-vl:235b", 143, 160, 64, 192),
    Tier("qwen3-vl:32b", 21, 24, 24, 48, ((16,32),)),
    Tier("qwen3-vl:30b", 20, 22, 24, 40, ((12,32),)),
    Tier("qwen3-vl:8b", 6.2, 8, 16, 24),
    Tier("qwen2.5vl:7b", 6, 8, 16, 24),
    Tier("qwen3-vl:4b", 3.3, 6, 12, 20),
    Tier(BASE, 3.2, 4, 12, 16),
    Tier("qwen3-vl:2b", 1.9, 3, 8, 10),
    Tier(TEXT, 1.4, 0, 6, 6),
)
MODELS = {t.name:t for t in TIERS}


def ram_gib():
    try:
        if os.name == "nt":
            import ctypes
            status = (ctypes.c_ulonglong * 8)()
            status[0] = ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return status[1] / 2**30
        if platform.system() == "Darwin":
            return int(sp.check_output(["sysctl","-n","hw.memsize"], timeout=5)) / 2**30
        return os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 2**30
    except (AttributeError, ValueError, OSError, sp.SubprocessError):
        return 0


def gpu_gib():
    # Dedicated memory only. Never add multiple cards or count unified RAM twice.
    devices = []
    try:
        out = sp.check_output(["nvidia-smi","--query-gpu=memory.total",
                               "--format=csv,noheader,nounits"],
                              text=True, stderr=sp.DEVNULL, timeout=5)
        devices.extend(int(s)/1024 for s in out.split() if s.isdigit())
    except (OSError, sp.SubprocessError):
        pass
    for path in Path("/sys/class/drm").glob("card*/device/mem_info_vram_total"):
        try:
            devices.append(int(path.read_text()) / 2**30)
        except (OSError, ValueError):
            pass
    return max(devices,default=0)


def detect():
    path = Path(os.environ.get("OLLAMA_MODELS") or Path.home()/".ollama/models").expanduser().resolve()
    while not path.exists() and path.parent != path:
        path = path.parent
    return Hardware(ram_gib(), gpu_gib(), shutil.disk_usage(path).free / 2**30)


def candidates(hw, installed=(), *, setup=False, requested="auto"):
    """During generation an absent model is never eligible, even with free disk."""
    if requested != "auto":
        if requested not in MODELS:
            raise ValueError("Unsupported local model")
        if not setup and requested not in installed:
            raise SystemExit(f"Missing {requested}. Run python setup_local.py --model {requested} first.")
        return [requested]
    if not hw.ram:
        raise SystemExit("RAM detection failed. Specify an explicit --model.")
    eligible = [t.name for t in TIERS if t.fits(hw) and
                (t.name in installed or (setup and hw.disk >= t.gb + 3))]
    if not eligible:
        raise SystemExit("No matching local model. Check memory and free disk, then run python setup_local.py.")
    return eligible
