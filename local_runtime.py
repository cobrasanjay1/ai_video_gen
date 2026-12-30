"""A temporary, loopback-only Ollama server for local inference and setup."""
import json
import os
import shutil
import socket
import subprocess as sp
import time
from contextlib import contextmanager, nullcontext
from hardware import MODELS, BASE as MODEL, TEXT as TEXT_MODEL
from http.client import HTTPConnection
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".local"
VOICE = "en_US-lessac-medium"



def executable():
    windows = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Programs/Ollama/ollama.exe"
    paths = [CACHE/"ollama/ollama.exe", CACHE/"ollama/ollama", windows,
             Path("/Applications/Ollama.app/Contents/Resources/ollama")]
    return next((str(p) for p in paths if p.is_file()), None) or shutil.which("ollama")


def request(port, endpoint, payload=None, timeout=600):
    # No HTTP proxy, DNS, redirects or configurable remote URL.
    conn = HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        body = json.dumps(payload).encode() if payload is not None else None
        conn.request("POST" if body else "GET", "/api/"+endpoint, body,
                     {"Content-Type":"application/json"})
        response = conn.getresponse()
        result = json.loads(response.read())
        if response.status != 200 or "error" in result:
            raise RuntimeError(result.get("error", f"Ollama HTTP {response.status}"))
        return result
    finally:
        conn.close()


@contextmanager
def server():
    binary = executable()
    if not binary:
        raise SystemExit("Ollama missing. Run python setup_local.py first.")
    CACHE.mkdir(exist_ok=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{port}", OLLAMA_NO_CLOUD="1",
               OLLAMA_NUM_PARALLEL="1", OLLAMA_MAX_LOADED_MODELS="1")
    flags = getattr(sp, "CREATE_NO_WINDOW", 0)
    with (CACHE/"ollama.log").open("ab") as log:
        proc = sp.Popen([binary,"serve"], env=env, stdout=log, stderr=log, creationflags=flags)
        try:
            for _ in range(120):
                if proc.poll() is not None:
                    break
                try:
                    request(port, "version", timeout=2)
                    break
                except OSError:
                    time.sleep(.25)
            else:
                raise RuntimeError("Local Ollama startup timed out. See .local/ollama.log")
            if proc.poll() is not None:
                raise RuntimeError("Ollama stopped. See .local/ollama.log")
            yield port, env
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=8)
                except sp.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def installed_models(port):
    return {m["name"] for m in request(port,"tags")["models"] if m["name"] in MODELS}


def installed(port, model):
    return model in installed_models(port)


@contextmanager
def inference(model, port=None):
    if model not in MODELS:
        raise ValueError("Only the bundled local model choices are supported")
    with (server() if port is None else nullcontext((port,None))) as (port, _):
        if not installed(port, model):
            raise SystemExit(f"Missing {model}. Run python setup_local.py --model {model} first.")
        def ask(prompt, schema, images=None, seed=23):
            msg = {"role":"user", "content":prompt}
            if images:
                msg["images"] = images
            answer = request(port,"chat",{
                "model":model, "messages":[msg], "stream":False, "format":schema,
                "keep_alive":"3m", "options":{"num_ctx":4096, "num_predict":1750,
                "temperature":.25,"seed":seed},
                **({"think":False} if model==TEXT_MODEL else {})})
            return json.loads(answer["message"]["content"])
        try:
            yield ask
        finally:
            try:
                request(port,"generate",{"model":model,"keep_alive":0,"stream":False},timeout=30)
            except (RuntimeError,OSError):
                pass
