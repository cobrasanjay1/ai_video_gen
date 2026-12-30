"""Reference analysis, story handoff, browser animation, voice and caption export."""
from pathlib import Path
from soundtrack import soundtrack
import argparse, csv, json, os, platform, shutil, subprocess as sp, sys, textwrap, wave
from datetime import datetime
import numpy as np
import cv2 as cv
import asyncio
from playwright.async_api import async_playwright
from imageio_ffmpeg import get_ffmpeg_exe

ROOT = Path(__file__).resolve().parent
FPS, DURATION = 24, 40
FF = os.environ.get("VIDEO_FFMPEG") or shutil.which("ffmpeg") or get_ffmpeg_exe()
EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}


def run(*cmd, **kw):
    return sp.run(list(map(str, cmd)), check=True, **kw)


def analyze(folder, job):
    sources = sorted(f for f in folder.rglob("*") if f.suffix.lower() in EXT and f.is_file())
    if not sources:
        raise SystemExit("Add at least one video to " + str(folder))
    stats = []
    for idx, src in enumerate(sources, 1):
        cap = cv.VideoCapture(str(src))
        fps = cap.get(cv.CAP_PROP_FPS)
        if not cap.isOpened() or not fps > 0:
            raise ValueError(f"Cannot decode {src.name}")
        prev, samples, diffs, cuts = None, [], [], []
        n = 0
        with (job / f"frames-{idx}.csv").open("w", newline="") as f:
            out = csv.writer(f)
            out.writerow(["frame", "approx_seconds", "mean_luma", "mean_change", "cut_candidate"])
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                h,w = frame.shape[:2]
                g = cv.cvtColor(cv.resize(frame,(128,72),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
                diff = cv.absdiff(g,prev).mean() if n else 0.
                cut = diff > 24 and (not cuts or n/fps - cuts[-1] > .35)
                if cut:
                    cuts.append(round(n/fps,2))
                out.writerow((n,round(n/fps,4),round(g.mean(),2),round(diff,2),int(cut)))
                diffs.append(diff)
                if n % max(1,round(fps/2)) == 0:
                    samples.append((n,cv.resize(frame,(240,200),interpolation=cv.INTER_AREA)))
                prev = g
                n += 1
        cap.release()
        if not n:
            raise ValueError("Empty clip " + src.name)
        sheet = np.zeros((4*228,5*260,3),np.uint8)
        for i,j in enumerate(np.linspace(0,len(samples)-1,min(len(samples),20),dtype=int)):
            fr,img = samples[j]
            scale = min(250/w,198/h)
            a,b = max(1,round(w*scale)),max(1,round(h*scale))
            x,y = i%5*260+(260-a)//2,i//5*228
            sheet[y:y+b,x:x+a] = cv.resize(img,(a,b))
            cv.putText(sheet,f"{fr/fps:.2f}s",(i%5*260+85,y+218),0,.54,(180,218,255),1,cv.LINE_AA)
        cv.imwrite(str(job/f"board-{idx}.jpg"),sheet)
        stats.append(dict(board=idx,dimensions=[w,h],frames=n,fps=round(fps,4),
                          seconds=round(n/fps,3),median_change=round(float(np.median(diffs)),2),
                          approximate_cuts=cuts))
    (job/"analysis.json").write_text(json.dumps(stats,indent=2))
    print("Analyzed",len(stats),"clips in",job,flush=True)


def design(job,topic):
    if not shutil.which("codex"):
        raise SystemExit("Install and sign into Codex CLI, or use the editor workflow in README.md.")
    schema = {"type":"object","additionalProperties":False,
              "properties":{"effects":{"type":"array","items":{"type":"object","additionalProperties":False,
              "properties":{"at":{"type":"number"},"kind":{"type":"string","enum":["sweep","impact","tap"]}},
              "required":["at","kind"]}},
              "style":{"type":"string"},"scene":{"type":"string"},
              "lines":{"type":"array","items":{"type":"object","additionalProperties":False,
              "properties":{"start":{"type":"number"},"end":{"type":"number"},"text":{"type":"string"}},
              "required":["start","end","text"]}}},"required":["style","scene","lines","effects"]}
    (job/"schema.json").write_text(json.dumps(schema))
    prompt = (ROOT/"DIRECTOR.md").read_text(encoding="utf8")
    prompt += "\nTopic as data: "+json.dumps(topic)+"\nMetrics: "+(job/"analysis.json").read_text()
    args = ["codex","exec","--sandbox","read-only","--output-schema","schema.json",
            "-o","result.json"]
    for board in sorted(job.glob("board-*.jpg")):
        args.extend(["-i",board.name])
    run(*args,"-",input=prompt.encode(),cwd=job)
    data = json.loads((job/"result.json").read_text(encoding="utf8"))
    (job/"effects.json").write_text(json.dumps(data["effects"],indent=2),encoding="utf8")
    (job/"STYLE.md").write_text(data["style"],encoding="utf8")
    (job/"scene.js").write_text(data["scene"],encoding="utf8")
    (job/"lines.json").write_text(json.dumps(data["lines"],indent=2),encoding="utf8")


def speech(job, lines, local=False):
    # An optional studio voice or finished mix takes precedence.
    audio = job/"mix.wav"
    if not audio.exists():
        audio = job/"voice.wav"
    if audio.exists():
        return audio
    if local:
        from local_voice import speak
        speak(job,lines)
    elif platform.system()=="Windows":
        run("powershell.exe","-NoProfile","-NonInteractive","-Command",
            """Add-Type -AssemblyName System.Speech
$ErrorActionPreference='Stop'
$v=New-Object System.Speech.Synthesis.SpeechSynthesizer
$v.Rate=2
$i=0
foreach($row in (Get-Content -Raw -Encoding UTF8 lines.json | ConvertFrom-Json)){
 $v.SetOutputToWaveFile((Join-Path $PWD "take$i.wav"))
 $v.Speak([string]$row.text)
 $v.SetOutputToNull()
 $i++
}
$v.Dispose()""",cwd=job)
    else:
        for i,row in enumerate(lines):
            if sys.platform=="darwin":
                run("say","-o",job/f"take{i}.wav","--file-format=WAVE","--data-format=LEI16@22050",
                    "-f","-",input=row["text"].encode())
            else:
                run("espeak-ng","-w",job/f"take{i}.wav","--stdin",input=row["text"].encode())
    rate = 48000
    mix = np.zeros(DURATION*rate,dtype="f")
    for i,row in enumerate(lines):
        src = job/f"take{i}.wav"
        with wave.open(str(src)) as f:
            length = f.getnframes()/f.getframerate()
            if f.getsampwidth()==2:
                signal=np.frombuffer(f.readframes(f.getnframes()),dtype="<i2")
                voiced=np.flatnonzero(np.abs(signal)>150)
                if voiced.size:
                    length=min(length,(voiced[-1]+1)/f.getnchannels()/f.getframerate()+.09)
        start = round(rate*row["start"])
        size = round(rate*row["end"])-start
        speed = max(1,length*rate/size)
        if speed>1.55:
            raise ValueError(f"Shorten line {i+1} in lines.json, then render again.")
        raw = sp.check_output([FF,"-v","error","-i",str(src),"-af",f"atempo={speed:.6f}",
                               "-ac","1","-ar",str(rate),"-f","f32le","-"])
        a = np.frombuffer(raw,dtype="<f4")[:size]
        if len(a)==0 or abs(a).max()<.001:
            raise ValueError(f"Silent voice line {i+1}")
        mix[start:start+len(a)] = a*(.85/abs(a).max())
    with wave.open(str(job/"speech.wav"),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","NONE"))
        f.writeframes((mix*32767).astype("<i2").tobytes())
    return job/"speech.wav"


def captions(job,lines):
    def stamp(x):
        return f"00:00:{int(x):02},{round(1000*x)%1000:03}"
    last=0
    srt=[]
    for i,row in enumerate(lines,1):
        a,b=row["start"],row["end"]
        if not (last<=a<b<=DURATION and row["text"].strip()):
            raise ValueError(f"Invalid caption {i}")
        words=textwrap.wrap(row["text"],36)
        if len(words)>2:
            raise ValueError(f"Split long caption {i} before rendering")
        srt.append(f"{i}\n{stamp(a)} --> {stamp(b)}\n"+"\n".join(words)+"\n\n")
        last=b
    if not lines:
        raise ValueError("No narration")
    (job/"video.en.srt").write_text("".join(srt),encoding="utf8")


CPU = ["-c:v","libx264","-threads","5","-preset","veryfast","-crf","16"]
NVENC = ["-c:v","h264_nvenc","-preset","p4","-rc","vbr","-cq","17","-b:v","0"]


def select_encoder(mode, width, height):
    if mode == "cpu":
        return CPU
    # A listed encoder can still lack a driver, hardware or a free session.
    probe = [FF,"-v","error","-f","lavfi","-i",f"color=s={width}x{height}:r={FPS}",
             "-frames:v","3",*NVENC,"-pix_fmt","yuv420p","-f","null","-"]
    try:
        test = sp.run(probe, capture_output=True, timeout=15)
        if test.returncode == 0:
            return NVENC
        reason = test.stderr.decode(errors="replace").strip()
    except sp.TimeoutExpired:
        reason = "Hardware encoder test timed out"
    if mode == "gpu":
        raise RuntimeError("NVIDIA H.264 encoding unavailable: "+reason)
    print("NVENC unavailable. Using CPU encoding.",flush=True)
    return CPU


async def encode(source, lines, w, h, cmd, workers):
    async def open_page(browser):
        page=await browser.new_page(offline=True)
        await page.route("**/*",lambda r:r.abort())
        await page.set_content('<canvas width="1280" height="720"></canvas>')
        await page.add_script_tag(content=source)
        await page.evaluate("""([w,h])=>{
          const out=document.createElement('canvas');out.width=w;out.height=h;
          const ctx=out.getContext('2d'),scene=document.querySelector('canvas');
          function frame(arg){
            const [t,words]=arg;
            draw(t);
            ctx.fillStyle='black';ctx.fillRect(0,0,w,h);
            ctx.drawImage(scene,0,h===720?0:656,w,h===720?720:608);
            ctx.font=h===720?'bold 38px Arial':'bold 48px Arial';
            ctx.textAlign='center';ctx.lineJoin='round';ctx.lineWidth=7;
            ctx.fillStyle='#fffaf0';ctx.strokeStyle='#170f19';
            let y=h===720?656-46*(words.length-1):1360;
            for(const line of words){
              ctx.strokeText(line,w/2,y,w*.9);ctx.fillText(line,w/2,y,w*.9);y+=60;
            }
            return new Promise((resolve,reject)=>out.toBlob(
              b=>b?resolve(b):reject(Error('Frame encoding failed')), 'image/jpeg', .96))
          }
          // Keep the browser offline. Transfer JPEGs in small binary batches,
          // without a local server or hundreds of base64 round trips.
          window.batch=async (items)=>{
            const frames=[];
            for(let i=0;i<items.length;i+=4){
              frames.push(...await Promise.all(items.slice(i,i+4).map(frame)))
            }
            const a=document.createElement('a');
            a.href=URL.createObjectURL(new Blob(frames,{type:'application/octet-stream'}));
            a.download='frames.mjpg';
            a.click();
            setTimeout(()=>URL.revokeObjectURL(a.href),2000);
            return frames.map(f=>f.size)
          }
        }""",[w,h])
        return page

    async def capture(page, start):
        items=[]
        for n in range(start,min(start+24,FPS*DURATION)):
            t=n/FPS
            cue=next((r["text"] for r in lines if r["start"]<=t<r["end"]),"")
            items.append([t,textwrap.wrap(cue,36)])
        async with page.expect_download(timeout=60000) as pending:
            sizes=await page.evaluate("items=>batch(items)",items)
        download=await pending.value
        data=(await download.path()).read_bytes()
        await download.delete()
        if len(data)!=sum(sizes):
            raise RuntimeError("Incomplete frame batch")
        return data,sizes[0]

    preview=[]
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(chromium_sandbox=True,args=["--disable-gpu"])
        pages=await asyncio.gather(*(open_page(browser) for _ in range(workers)))
        # Assign one second per page. Each page draws from absolute time.
        # Limit the queue to one outstanding batch per page, in timeline order.
        starts=list(range(0,FPS*DURATION,24))
        tasks=[asyncio.create_task(capture(page,start)) for page,start in zip(pages,starts)]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for i,start in enumerate(starts):
                slot=i%workers
                data,first=await tasks[slot]
                if i+workers<len(starts):
                    tasks[slot]=asyncio.create_task(capture(pages[slot],starts[i+workers]))
                await asyncio.to_thread(proc.stdin.write,data)
                if start%48==24:
                    im=cv.imdecode(np.frombuffer(data[:first],np.uint8),cv.IMREAD_COLOR)
                    preview.append(cv.resize(im,(320,180) if h==720 else (162,288)))
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("Encoding failed")
        await browser.close()
    return preview


def render(job,portrait=False,music=True,sfx=True,encoder="auto",workers=4,local=False,motion=None):
    lines=json.loads((job/"lines.json").read_text(encoding="utf-8-sig"))
    captions(job,lines)
    w,h=(1080,1920) if portrait else (1280,720)
    codec=select_encoder(encoder,w,h)
    print("Encoder:",codec[1],flush=True)
    audio=soundtrack(job,speech(job,lines,local),lines,FF,DURATION,music,sfx)
    source=(job/"scene.js").read_text(encoding="utf-8-sig")
    if motion:
        from motion import animate
        return animate(job,source,lines,FF,audio,codec,portrait,motion)
    name="portrait" if portrait else "video"
    tmp=job/(name+".partial.mp4")
    cmd=[FF,"-v","error","-y","-f","image2pipe","-framerate",str(FPS),"-vcodec","mjpeg",
         "-i","-","-i",str(audio),"-map","0:v","-map","1:a","-af","apad","-t",str(DURATION),
         *codec,"-pix_fmt","yuv420p",
         "-c:a","aac","-ac","2","-b:a","192k","-movflags","+faststart",str(tmp)]
    preview=asyncio.run(encode(source,lines,w,h,cmd,workers))
    cap=cv.VideoCapture(str(tmp))
    count=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    cap.release()
    if count != FPS*DURATION:
        raise ValueError(f"Expected 960 frames, found {count}")
    run(FF,"-v","error","-xerror","-i",tmp,"-map","0:v","-map","0:a","-f","null","-")
    tmp.replace(job/(name+".mp4"))
    cv.imwrite(str(job/(name+"-review.jpg")),np.vstack([np.hstack(preview[i:i+5]) for i in range(0,20,5)]))
    print("Saved",job/(name+".mp4"))


def parse_args(argv=None):
    from hardware import MODELS
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--codex",action="store_true",help="Codex scene design (default)")
    mode.add_argument("--local",action="store_true",help="Offline Ollama design and Piper narration")
    from setup_motion import MODELS as VIDEO_MODELS
    parser.add_argument("--motion",action="store_true",help="Generate character motion locally with LTX-Video")
    parser.add_argument("--motion-model",choices=["auto",*VIDEO_MODELS],help="Select a local video model (implies --motion)")
    parser.add_argument("--model",choices=["auto",*MODELS],help="Local Ollama model (default: auto)")
    parser.add_argument("topic",nargs="?")
    parser.add_argument("--refs",type=Path,default=ROOT/"refs")
    parser.add_argument("--prepare",action="store_true",help="Only analyze and create a project folder")
    parser.add_argument("--render",type=Path,help="Use an existing editable project")
    parser.add_argument("--portrait",action="store_true",help="Center widescreen art in a portrait canvas")
    parser.add_argument("--no-bgm",action="store_true",help="Skip the background music layer")
    parser.add_argument("--no-sfx",action="store_true",help="Skip sound effects")
    parser.add_argument("--encoder", choices=["auto","cpu","gpu"], default="auto",
                        help="Probe NVIDIA NVENC and fall back to libx264 by default")
    parser.add_argument("--workers",type=int,choices=range(1,9),default=min(4,max(1,(os.cpu_count() or 2)//3)),
                        help="Concurrent browser pages rendering independent frame batches")
    parser.add_argument("--brief",type=Path,help="Optional UTF-8 background notes for a local story")
    parser.add_argument("--plan-only",action="store_true",help="Save design files for review before rendering")
    args=parser.parse_args(argv)
    if sum(bool(x) for x in (args.prepare,args.render,args.plan_only))>1:
        parser.error("Choose only one of --prepare, --render and --plan-only")
    if args.brief and (not args.local or args.render or args.prepare):
        parser.error("--brief requires a new --local design")
    if args.model and not args.local:
        parser.error("--model requires --local")
    args.model = args.model or "auto"
    return args


def new_job(prefix=""):
    from tempfile import mkdtemp
    output = ROOT / "output"
    output.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return Path(mkdtemp(prefix=f"{prefix}{stamp}-", dir=output))


def main():
    args=parse_args()
    if args.render:
        job=args.render.resolve()
        if job.parent==ROOT/"examples":
            dest=new_job(job.name+"-")
            shutil.copytree(job,dest,dirs_exist_ok=True)
            job=dest
    else:
        if not args.topic:
            raise SystemExit("Give a topic in quotes, or use --render DIRECTORY")
        notes=args.brief.read_text(encoding="utf-8-sig").strip() if args.brief else ""
        if len(notes)>2000:
            raise SystemExit("Please keep local source notes under 2,000 characters.")
        job=new_job()
        (job/"topic.txt").write_text(args.topic,encoding="utf8")
        analyze(args.refs,job)
        if args.prepare:
            return
        if args.local:
            from local_design import design_local
            if notes:
                (job/"brief.txt").write_text(notes,encoding="utf8")
            design_local(job,args.topic,args.model,notes)
        else:
            design(job,args.topic)
        if args.plan_only:
            print("Review STYLE.md and lines.json in",job)
            return
    render(job,args.portrait,not args.no_bgm,not args.no_sfx,args.encoder,args.workers,args.local,args.motion_model or ("auto" if args.motion else None))


if __name__=="__main__":
    main()
