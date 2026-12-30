"""Run once online. Rendering with --local never installs or pulls anything."""
import argparse
import os
from pathlib import Path
import subprocess as sp
import sys
import venv
from local_runtime import ROOT, CACHE, MODEL, TEXT_MODEL, VOICE, executable, server, installed

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",choices=[MODEL,TEXT_MODEL],default=MODEL)
    args = parser.parse_args()
    v = ROOT/".venv"
    python = v/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    if not python.exists():
        venv.create(v,with_pip=True)
    CACHE.mkdir(exist_ok=True)
    requirements=ROOT/"requirements.txt"
    def module(*args):
        sp.run([str(python),"-m",*map(str,args)],check=True,cwd=ROOT)
    module("pip","install","-r",requirements,"piper-tts>=1.9,<2")
    module("playwright","install","--only-shell","chromium")
    (v/"installed-requirements.txt").write_bytes(requirements.read_bytes())
    voice=CACHE/(VOICE+".onnx")
    if not voice.is_file() or not voice.with_suffix(".onnx.json").is_file():
        module("piper.download_voices","--download-dir",CACHE,VOICE)
    if not executable():
        raise SystemExit("Install Ollama from https://ollama.com/download and rerun python setup_local.py")
    with server() as (port,env):
        if not installed(port,args.model):
            sp.run([executable(),"pull",args.model],env=env,check=True)
        if not installed(port,args.model):
            raise RuntimeError("Ollama could not find the installed model")
    module("local_voice")
    print("Offline setup complete for", args.model)

if __name__=="__main__":
    main()
