"""Local stereo mix for a narrated cut. The source stems stay untouched."""
from pathlib import Path
import json
import subprocess as sp
import wave
import numpy as np

RATE = 48000
DEFAULT = Path(__file__).resolve().parent / "assets" / "underscore.m4a"


def read_audio(ff, path, duration, loop=False):
    cmd = [ff, "-v", "error"]
    if loop:
        cmd += ["-stream_loop", "-1"]
    raw = sp.check_output(cmd + ["-i", str(path), "-t", str(duration), "-ar", str(RATE),
                                  "-ac", "2", "-f", "f32le", "-"])
    x = np.frombuffer(raw, "<f4").reshape(-1, 2)
    if not len(x) or not np.isfinite(x).all() or np.max(np.abs(x)) < .0001:
        raise ValueError(f"Missing or silent audio in {path.name}")
    return np.pad(x, ((0, max(0, duration*RATE-len(x))), (0,0)))[:duration*RATE]


def levels(track):
    # One measurement per 10 ms. Quiet gaps are excluded from gain matching.
    return np.sqrt(np.mean(track.reshape(-1, RATE//100, 2)**2, axis=(1,2)))


def effects(job, lines, duration):
    path = job/"effects.json"
    cues = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else []
    if not cues:
        cues = [{"at":line["start"], "kind":"sweep"} for line in lines[3::4]]
        cues.append({"at":lines[-1]["start"], "kind":"impact"})
        if len(cues)>1 and cues[-1]["at"]==cues[-2]["at"]:
            cues.pop(-2)
    out = np.zeros((duration*RATE,2),dtype="f")
    rng = np.random.default_rng(81)
    for i,cue in enumerate(cues):
        at, kind = cue["at"], cue["kind"]
        if not 0 <= at < duration or kind not in {"sweep","impact","tap"}:
            raise ValueError(f"Invalid effect {cue}")
        n = int(RATE*{"sweep":.68, "impact":.88, "tap":.15}[kind])
        t = np.arange(n)/RATE
        start = round(at*RATE)
        if kind=="sweep":
            start -= n//2
            noise = rng.normal(size=n)
            air = np.convolve(noise,np.ones(19)/19,"same")
            x = (.17*air + .009*noise)*np.sin(np.pi*np.arange(n)/n)**4
        elif kind=="impact":
            x = .14*np.sin(2*np.pi*(54*t-1.2*np.exp(-33*t)))*np.exp(-6*t)
            x += .04*rng.normal(size=n)*np.exp(-44*t)
        else:
            x = (.13*np.sin(2*np.pi*380*t)+.06*rng.normal(size=n))*np.exp(-44*t)
        x *= np.minimum(1,t*800)
        lo,hi=max(0,start),min(start+n,len(out))
        pan=.16*(-1)**i
        out[lo:hi] += x[lo-start:hi-start,None]*[1-pan,1+pan]
    return out


def soundtrack(job, voice, lines, ff, duration, music=True, sfx=True):
    if voice.name=="mix.wav":
        print("Using finished mix.wav without layering additional audio.")
        return voice
    if not music and not sfx:
        return voice
    speech = read_audio(ff,voice,duration)
    rms = levels(speech)
    ref = np.percentile(rms[rms>rms.max()*.06],70)
    speech *= .135/ref
    mix = speech.copy()
    if music:
        path = job/"bgm.wav" if (job/"bgm.wav").is_file() else DEFAULT
        bed = read_audio(ff,path,duration,loop=True)
        loud = levels(bed)
        bed *= .063/np.percentile(loud[loud>loud.max()*.05],75)
        # Anticipate speech and hold through breaths. Smooth the volume change.
        active = np.convolve((rms > ref*.1).astype(float),np.ones(42),"full")[12:12+len(rms)] > 0
        window = np.hanning(27)
        duck = np.convolve(active,window/window.sum(),"same")
        gain = np.interp(np.arange(len(mix))/480,np.arange(len(duck)),1-.62*duck)
        mix += bed*gain[:,None]
    if sfx:
        mix += effects(job,lines,duration)
    fade = np.linspace(0,1,int(.02*RATE))
    mix[:len(fade)] *= fade[:,None]
    tail = np.linspace(1,0,int(.75*RATE))
    mix[-len(tail):] *= tail[:,None]
    result=job/"soundtrack.wav"
    with wave.open(str(result),"wb") as f:
        f.setparams((2,2,RATE,0,"NONE","NONE"))
        f.writeframes((.94*np.tanh(mix*1.16)*32767).astype("<i2").tobytes())
    return result
