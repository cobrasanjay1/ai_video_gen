# AI Video Gen

Make a 40-second animated short from a reference video and a topic. The default output is 1280 × 720 H.264 at 24 fps with English narration, automatically ducked instrumental music, timed sound effects, visible subtitles, a separate SRT and an editable Canvas animation. The portrait option centers the same artwork on a 1080 × 1920 black canvas.

## Start here

Clone with an account that can access this private repo. Use Python 3.11 or 3.12 and Git. For default mode sign in to Codex CLI. For local mode follow [offline setup](#offline-setup) after cloning. Default speech uses Windows PowerShell and a desktop voice, espeak-ng on Linux or say on macOS. Windows is the tested platform.

~~~powershell
git clone https://github.com/cobrasanjay1/ai_video_gen.git
cd ai_video_gen
# Put the reference video in refs/ before running the next line
python make_video.py "How a solar eclipse happens"
~~~

The launcher creates a local .venv and installs the dependencies and Chromium on first use. Use make_video.py for every command below if your virtual environment is inactive. To skip model access and test the example first, use `python make_video.py --render examples/draupadi`.

For manual setup run `python -m venv .venv`, activate it, then run `python -m pip install -r requirements.txt` and `python -m playwright install chromium`. On Linux, Chromium may need `python -m playwright install --with-deps chromium`. FFmpeg comes with imageio-ffmpeg. A system ffmpeg on PATH takes precedence.

## Choose a generator

**Codex is the default.** The flag `--codex` makes that choice explicit. A normal new-topic command sends the topic and sampled reference boards to Codex. Use `--local` to keep inference on this machine. The modes are mutually exclusive. Rerendering an existing project skips scene design in both modes.

| Command | Scene design | Narration |
| --- | --- | --- |
| `python make_video.py "Topic"` | Codex CLI | Operating system voice |
| `python make_video.py --codex "Topic"` | Codex CLI | Operating system voice |
| `python make_video.py --local "Topic"` | Automatic hardware selection in Ollama | Piper |
| `python make_video.py --local --model qwen3:1.7b "Topic"` | Qwen3 1.7B with OpenCV measurements | Piper |

## Offline setup

On a new machine, install [Ollama](https://ollama.com/download) and Python 3.11 or 3.12. Use a terminal in the cloned repository. The setup command needs internet once to install the Python packages, headless Chromium, the [Lessac English voice](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium) and the selected model. Allow several GB of disk space. Check model and voice licenses for your use case. No Codex login or paid subscription is needed for this mode.

~~~powershell
python setup_local.py
# Put your clips inside refs/ first. Generation can now run offline.
python make_video.py --local "Draupadi Vastraharan" --refs refs
~~~

### Automatic model selection

Run `python setup_local.py --recommend` to preview the choice and estimated download without installing anything. Run `python setup_local.py` after a hardware upgrade to install and test the recommended model. Codex remains the default for new projects unless you specify `--local`.

The preference order in [hardware.py](hardware.py) uses system RAM, the largest detected GPU memory and free model storage. It estimates capacity, so a large model that runs partly on the CPU may be slow. Examples assume sufficient disk space.

| GPU memory / system RAM | Preferred model |
|---|---|
| 4 / 16 GiB | Qwen2.5-VL 3B |
| 6 / 16 GiB | Qwen3-VL 4B |
| 8 / 16 GiB | Qwen3-VL 8B |
| 12 / 32 GiB | Qwen3-VL 30B |
| 16 / 32 GiB or 24 / 24 GiB | Qwen3-VL 32B |

Systems with at least 192 GiB RAM or 160 GiB GPU memory and 64 GiB RAM can select [Qwen3-VL 235B](https://ollama.com/library/qwen3-vl), a roughly 143 GB download. Setup reserves an extra 3 GiB in its estimates and tests a structured response with a sample image for vision models. Automatic fallback tries compatible installed models. Generation never downloads models. Check direction.json for the model used. To pin a model, supply the same `--model` tag to setup and generation. A pinned choice disables fallback.

For a smaller text-only model use these commands. You can install both options.

~~~powershell
python setup_local.py --model qwen3:1.7b
python make_video.py --local --model qwen3:1.7b "How a wheel turns"
~~~

The offline launcher bypasses the dependency installer during generation. It starts a temporary Ollama process on a private loopback port with cloud features disabled, uses an installed model, and stops its own process before rendering. It never falls back to Codex. The model lives in Ollama's normal cache. The ignored .local/ directory holds the voice and logs and can also contain a portable runtime in .local/ollama/. For a new clone run setup again. Ollama can reuse an existing model cache.

### Optional local character animation

Use this second setup after local setup on Windows with an NVIDIA CUDA GPU, a recent driver, curl and Git. Preview the estimated weight download first. Allow extra space for the GPU runtime, its installer cache and intermediate frames. Check the [LTX-Video model license](https://huggingface.co/Lightricks/LTX-Video) before use.

```powershell
python setup_motion.py --recommend
python setup_motion.py
python make_video.py --local --motion --render examples/draupadi
python make_video.py --local --motion "Your topic" --refs refs
```

Use `--render output/JOB` to animate an existing trusted project. Without `--local`, new scene design still uses Codex. The optional motion stage runs locally in either case. Without `--motion` the standard renderer stays active.

| Dedicated VRAM / RAM minimum | Automatic selection | Approx. weights including T5 |
|---|---|---|
| 4 / 16 GiB | LTX 2B distilled | 11.2 GB |
| 12 / 32 GiB | LTX 13B distilled FP8 | 20.6 GB |
| 24 / 48 GiB | LTX 13B distilled | 33.5 GB |

Setup prefers the largest tier estimated to fit GPU, RAM and disk. Rendering selects from installed models only. These thresholds estimate capacity and are not performance benchmarks. Close other GPU apps if memory is tight. Pin with `python setup_motion.py --model ltx2b` and `--motion-model ltx2b` during generation. Other tags are `ltx13b-fp8` and `ltx13b`. Explicit selections bypass the memory estimate.

The motion stage uses ComfyUI as a Python library without starting a web service. LTX generates each shot using the first, middle and last poses from the artwork. The court example has 16 hand-timed shots. Other scenes use narration boundaries and may need custom timing. Output goes to motion.mp4 or motion-portrait.mp4 with captions and the project audio. The small GPU profile generates 512×288 frames before upscaling. Review faces, hands, fabric and pose transitions. Generated motion may change character details and does not guarantee lip sync.

Completed shots are cached in the job's motion folder. Rerun the same command to resume. Keep this folder until satisfied, then remove it to free disk space. The file motion/shots.json records the prompts, model, seeds and timing.

### What the local model does

OpenCV measures all frames. The vision path shows the model a 12-image montage of selected active-picture crops across the input clips. The small model path uses color and motion measurements only. The model plans ten beats, narration, framing and sound cues. The default renderer uses local artwork and interpolated motion. It does not synthesize photoreal footage or learn new character rigs from references. The Draupadi episode reuses the included court choreography with new narration, shot choices and lighting. Other topics use a limited vocabulary of animated symbols, figures and backgrounds. Review factual claims, names and timing, especially with smaller models.

To supply background facts, pass a UTF-8 text file of up to 2,000 characters with `--brief`. To inspect before rendering, use `--plan-only`. Replace JOB below with the printed project directory.

~~~powershell
python make_video.py --local "How a solar eclipse happens" --brief refs/notes.txt --plan-only
python make_video.py --local --render JOB
python make_video.py --local --render JOB --portrait
~~~

Inspect STYLE.md, direction.json, plan.json, scene.js, effects.json and lines.json. The plan is a snapshot. Edit scene.js to change art, and lines.json for speech and captions. The court rig uses short action notes when a generated line fails timing checks. These lines have used_action_note in plan.json. Local and Codex exports both use the existing subtitle, music, effects, parallel render and NVENC paths. A complete mix.wav or separate voice.wav still overrides synthesized speech.

Check the offline renderer alone with `python make_video.py --local --render examples/draupadi`. Run `python -m unittest test_modes` in the activated environment for routing and offline contract tests. The tests stub model calls.

## Make a video with Codex

Put one or more short videos you can use in **refs/**. Keep one visual style per run. Choose either workflow.

**Editor** — Open this repo in Codex. Ask “Use refs/ to make a 40-second animated video about how a solar eclipse happens, with narration and subtitles.” The editor follows [AGENTS.md](AGENTS.md), inspects the references and writes the animation. This route also supports production review and revisions in chat.

**Terminal** — After signing in to the Codex CLI, run this from the activated environment.

~~~powershell
python video.py "How a solar eclipse happens"
~~~

To select a reference folder and export in portrait format, use

~~~powershell
python video.py "How a solar eclipse happens" --refs refs/astronomy --portrait
~~~

The Codex terminal workflow sends the topic, metrics and sampled image boards to Codex for scene design. Use clips you have permission to share. Model access, usage limits and charges depend on your account. No API key belongs in the repository. The built-in analyzer and renderer run locally. Never render untrusted JavaScript. Generated art and timing can need review.

## Try the renderer without model access

~~~powershell
python video.py --render examples/draupadi
~~~

This copies the [editable example](examples/draupadi) into output/ and synthesizes the narration on your computer. No reference clip, API key or private soundtrack is required for this test. The example uses rigged 2D characters. Its local voice differs from the studio mix. Music and effects are enabled in this example and all new projects.

## Faster rendering

The default renderer draws independent one-second batches on up to four CPU browser workers and passes binary JPEGs to FFmpeg in time order. It first tests the NVIDIA H.264 encoder (NVENC) at the requested resolution. If that test fails it selects CPU encoding (libx264). This speeds up export. Reference analysis, model calls and voice synthesis use their existing paths.

~~~powershell
python make_video.py --render examples/draupadi --encoder gpu
python make_video.py --render JOB --encoder cpu --workers 2
~~~

Use `--encoder auto` (default) for portability. Use `--encoder gpu` to require NVENC and show the driver or FFmpeg error if it fails. Set VIDEO_FFMPEG to an NVENC-capable FFmpeg executable if needed. With limited memory or a legacy scene that depends on previous frames, set `--workers 1`. The worker count accepts 1 to 8. The default is one per three logical CPUs, capped at four and never below one.

One Windows RTX 3050 Laptop test of the included 40-second 720p example took 52.3 seconds with the original renderer, 17.7 seconds with four workers and CPU encoding, and 16.5 seconds with four workers and NVENC. These are single runs including speech, mixing and output checks. Results depend on hardware, load and scene complexity. Hardware encoding may produce a larger file.

## Audio and captions

The default command includes narration, burned-in English captions, SRT, a bundled original instrumental score made with Sound, and local sound effects. The same score is used across projects unless you supply a replacement. No music service or downloads are needed at render time. Music levels follow the recorded voice.

Place a licensed or original bgm.wav in the job folder to change the music. Short tracks loop. Use voice.wav for a custom narrator. A finished mix.wav overrides all automatic layers, including the switches below. Keep it aligned to the 40-second cut.

Edit effects.json to place each sweep, tap or impact at an action in seconds. Missing or empty cue lists use narration transitions. To omit a layer, pass --no-bgm or --no-sfx. Neither option changes captions.

~~~powershell
python make_video.py --render JOB --no-bgm
~~~

## Edit and rerender

Each new project lives under **output/**. Replace JOB with the actual path printed by the tool, for example output/20261230-093000-123456.

~~~powershell
python video.py --prepare "A new story" --refs refs
python video.py --render JOB
python video.py --render JOB --portrait
~~~

Preparation measures every decoded frame and writes frames-N.csv, approximate cut candidates and timestamped boards with up to 20 thumbnails per clip. Times use nominal FPS, so variable-rate footage can drift. The analyzer does not transcribe audio. For manual preparation, follow [DIRECTOR.md](DIRECTOR.md) to create scene.js, effects.json and lines.json before rendering. A normal topic run writes these automatically. If the CLI returns a bad scene, correct those files and rerender the job.

| File | Purpose |
| --- | --- |
| STYLE.md | Observations and planned shots from the design step |
| scene.js | Deterministic draw(t) function, full frame on each call |
| lines.json | Timed English speech and captions, in seconds |
| effects.json | Sound effects with at and kind fields |
| bgm.wav or voice.wav | Optional replacement instrumental or voice |
| soundtrack.wav | Automatic stereo mix for the current render |
| mix.wav | Optional finished soundtrack that takes priority |
| video.mp4 or portrait.mp4 | Encoded movie with burned-in subtitles |
| video.en.srt | Editable subtitles for the same timeline |
| video-review.jpg or portrait-review.jpg | Twenty frames to check framing and text |

Keep cues ordered, with no overlaps. Allow at most two lines of 36 characters each. Shorten any cue that needs excessively fast speech. When editing lines, update any supplied WAV too. Rendering again replaces that format in the same job.

## Reference studies and optional skills

The two studies in docs/ show different approaches to shot planning. Their original footage, reports and frame sheets stay local. Neither study is automatically imposed on new topics.

For a deeper editor workflow, run `python install_skills.py` to copy a pinned set of third-party skills into .agents/skills. Review those upstream projects and their licenses before enabling them. Restart the editor for discovery. This is optional. Watch and REA Video may need their own runtime dependencies and system FFmpeg with ffprobe. Follow each upstream setup guide when using those tools. Three.js is optional and is not needed by the included Canvas renderer.

The repository excludes reference clips, rendered media, generated project folders, local environments, third-party installations and private Sound continuation files.
