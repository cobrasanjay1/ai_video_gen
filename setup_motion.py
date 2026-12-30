"""Optional, one-time online setup for local image-guided video diffusion."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess as sp
import sys
import os
from hardware import detect

ROOT = Path(__file__).resolve().parent
HOME = ROOT / ".local"
UI = HOME / "ComfyUI"
WEIGHTS = HOME / "motion"
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name=="nt" else "bin/python")
COMMIT = "b8730510db30c8858e1e5d8e126ef19eac395560"
LTX = "Lightricks/LTX-Video/resolve/8984fa25007f376c1a299016d0957a37a2f797bb/"
ENC = "t5xxl_fp8_e4m3fn"
FILES = {
    ENC: ("comfyanonymous/flux_text_encoders/resolve/6af2a98e3f615bdfa612fbd85da93d1ed5f69ef5/"+ENC,
          4893934904,"7d330da4816157540d6bb7838bf63a0f02f573fc48ca4d8de34bb0cbfd514f09"),
    "ltx2b": (LTX+"ltxv-2b-0.9.6-distilled-04-25",6340744028,
              "94891bd4bd08de30d484befbfc54fdcffe6d1596a131baad700b9baa5e1de86b"),
    "ltx13b-fp8": (LTX+"ltxv-13b-0.9.8-distilled-fp8",15694280140,
                   "111a3d07baa17f520e98b571e7916139ae0865c9a24b7534529d6b9e74264db3"),
    "ltx13b": (LTX+"ltxv-13b-0.9.8-distilled",28579183564,
               "2c5f814744f04d8118e0b5bbfc0742655b51e41a6c090da66fde2936d651a9c9"),
}
MODELS = ("ltx13b","ltx13b-fp8","ltx2b")


def path(name):
    return WEIGHTS / (name+".safetensors")


def installed():
    return {name for name,(_,size,_) in FILES.items()
            if path(name).is_file() and path(name).stat().st_size==size}


def choose(hw, present, free, setup=False, model="auto"):
    for name,gpu,ram in [("ltx13b",24,48),("ltx13b-fp8",12,32),("ltx2b",4,16)]:
        if model not in ("auto",name):
            continue
        if model=="auto" and (round(hw.vram)<gpu or round(hw.ram)<ram):
            continue
        missing = {ENC,name} - present
        if setup and free >= sum(FILES[i][1] for i in missing) + 5*2**30:
            return name
        if not setup and not missing:
            return name
    raise SystemExit("No suitable motion model. Check CUDA, RAM and project storage. Run python setup_motion.py --recommend.")


def fetch(name):
    link,size,digest=FILES[name]
    dest=path(name)
    tmp=dest.with_suffix(".part")
    file=dest if dest.exists() else tmp
    if not dest.exists() and (not tmp.exists() or tmp.stat().st_size<size):
        for _ in range(12):
            result=sp.run(["curl","-fL","--connect-timeout","30","--speed-time","60",
                           "--speed-limit","8192","-C","-","-o",str(tmp),
                           "https://huggingface.co/"+link+".safetensors"])
            if result.returncode==0:
                break
        else:
            raise SystemExit("Transfer interrupted. Run setup_motion.py again to resume.")
    with file.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
            raise SystemExit(f"Invalid checksum for {file}. Remove this file and retry.")
    if file!=dest:
        tmp.replace(dest)
    print("Verified",name,flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--recommend",action="store_true")
    parser.add_argument("--model",choices=["auto",*MODELS],default="auto")
    args=parser.parse_args()
    hw=detect()
    free=shutil.disk_usage(ROOT).free
    present=installed()
    print(hw, "Project disk free: %.1f GiB"%(free/2**30),flush=True)
    model=choose(hw,present,free,True,args.model)
    print("Motion model:",model,"Weights to download: %.2f GB"%(sum(FILES[i][1] for i in {model,ENC}-present)/1e9),flush=True)
    if args.recommend:
        return
    if not PYTHON.exists():
        raise SystemExit("Run python setup_local.py first.")
    WEIGHTS.mkdir(parents=True,exist_ok=True)
    if not UI.exists():
        sp.run(["git","clone","--depth","1","--branch","v0.3.60","https://github.com/comfyanonymous/ComfyUI.git",str(UI)],check=True)
    if sp.check_output(["git","rev-parse","HEAD"],cwd=UI,text=True).strip()!=COMMIT:
        raise SystemExit("Unexpected ComfyUI revision in "+str(UI))
    def install(*packages):
        sp.run([str(PYTHON),"-m","pip","install","--timeout","180",*packages],check=True)
    install("pip>=25.2")
    install("torch==2.7.1","torchvision==0.22.1","torchaudio==2.7.1","--index-url","https://download.pytorch.org/whl/cu128")
    sp.run([str(PYTHON),"-c","import torch; assert torch.cuda.is_available(), 'CUDA GPU required'"],check=True)
    install("Pillow>=10,<13","einops","transformers==4.56.2","sentencepiece","safetensors","aiohttp","pyyaml","scipy","tqdm","psutil",
            "alembic","SQLAlchemy","av==15.1.0","soundfile","pydantic-settings","torchsde==0.2.6","kornia==0.8.1")
    for item in [model,ENC]:
        fetch(item)


if __name__=="__main__":
    main()
