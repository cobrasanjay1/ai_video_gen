"""Run once online. Rendering with --local never installs or pulls anything."""
import argparse
import os
import base64
import struct
import zlib
import subprocess as sp
import sys
import venv
from local_runtime import ROOT, CACHE, TEXT_MODEL, VOICE, executable, server, installed_models, inference
from hardware import MODELS, candidates, detect


def probe(port, model):
    # A local synthetic PNG exercises the image encoder as well as JSON output.
    def chunk(label, data):
        return (struct.pack(">I",len(data))+label+data+
                struct.pack(">I",zlib.crc32(label+data)))
    png=(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",224,224,8,2,0,0,0))
         +chunk(b"IDAT",zlib.compress((b"\0"+b"\x12\x43\xba"*224)*224))+chunk(b"IEND",b""))
    images=None if model==TEXT_MODEL else [base64.b64encode(png).decode()]
    with inference(model,port) as ask:
        result=ask("Reply with a JSON object with ready set to true.",
                   {"type":"object","properties":{"ready":{"type":"boolean"}},"required":["ready"]},images)
        if result.get("ready") is not True:
            raise RuntimeError("Model did not complete the structured output probe")


def provision(port, env, hw, requested):
    present=installed_models(port)
    for model in candidates(hw,present,setup=True,requested=requested):
        try:
            if model not in present:
                print(f"Downloading {model} (~{MODELS[model].gb:g} GB)",flush=True)
                sp.run([executable(),"pull",model],env=env,check=True)
                if model not in installed_models(port):
                    raise RuntimeError("Ollama could not find the installed model")
            print("Testing local inference:",model,flush=True)
            probe(port,model)
            return model
        except (RuntimeError, ValueError, OSError, sp.CalledProcessError) as exc:
            if requested != "auto":
                raise
            print(f"{model} failed: {exc}",flush=True)
            # Do not trigger a second large download on an inference failure.
            for backup in candidates(hw,present,setup=True):
                if backup in present and backup!=model:
                    try:
                        probe(port,backup)
                        return backup
                    except (OSError,RuntimeError,ValueError):
                        continue
            raise SystemExit("No working installed fallback. Try setup_local.py --model "+TEXT_MODEL) from exc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",choices=["auto",*MODELS],default="auto")
    parser.add_argument("--recommend",action="store_true",help="Print hardware recommendation and exit before installing anything")
    args = parser.parse_args()
    hw=detect()
    print("Local hardware:",hw,flush=True)
    if args.recommend:
        present=set()
        if executable():
            with server() as (port,_):
                present=installed_models(port)
        choice=candidates(hw,present,setup=True,requested=args.model)[0]
        status="installed" if choice in present else f"~{MODELS[choice].gb:g} GB download"
        print(f"Recommended: {choice} ({status})")
        return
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
        selected=provision(port,env,hw,args.model)
    module("local_voice")
    print("Offline setup complete for", selected)

if __name__=="__main__":
    main()
