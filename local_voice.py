"""Synthesize dry English narration locally, one timed line at a time."""
import wave
from local_runtime import CACHE, VOICE


def load():
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        from piper import PiperVoice, SynthesisConfig
    model=CACHE/(VOICE+".onnx")
    if not model.is_file():
        raise SystemExit("Missing Piper voice. Run python setup_local.py first.")
    return PiperVoice.load(str(model)), SynthesisConfig


def speak(job, lines):
    voice, config = load()
    # These spellings are for the English phonemizer. Captions keep the names intact.
    names = {"Draupadi":"[[dɹˈaʊpədˌiː]]", "Dushasana":"[[dʊʃˈɑːsənə]]", "Yudhishthira":"[[jʊdˈɪʃtɪɹə]]"}
    for i,line in enumerate(lines):
        text=line["text"]
        for name,spoken in names.items():
            for suffix in ("'s","’s"):
                text=text.replace(name+suffix,spoken[:-2]+"z]]")
            text=text.replace(name,spoken)
        with wave.open(str(job/f"take{i}.wav"),"wb") as out:
            voice.synthesize_wav(text, out, syn_config=config(length_scale=.98,noise_scale=.45))

if __name__=="__main__":
    load()
    print("Piper model loaded:",VOICE)
