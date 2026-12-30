"""Render local video diffusion from clean, timed animation poses. No server."""
from pathlib import Path
import base64
import gc
import hashlib
import json
import logging
import os
import subprocess as sp
import sys
import time
import cv2 as cv
import numpy as np
from setup_motion import UI, ENC, choose, installed, path
from hardware import detect

# Each time is a cut in examples/draupadi/scene.js. No conditioning across cuts.
COURT = [
    (0, "Two ivory dice tumble, bounce on a red board and settle, overhead shot."),
    (2, "Draupadi in a crimson sari strides forward, plants her feet and turns her head. Her hair sways behind her."),
    (5, "The queen spreads her arms and turns her palms upward, demanding an answer."),
    (6.58, "Close view of her face. She turns her head and speaks firmly, eyebrows tightening."),
    (8.75, "An elderly courtier with a white beard lowers his eyes, slowly bows his head in shame."),
    (10.75, "Wide view. The warrior braces his feet and tugs a long separate red banner. The fully clothed queen stands firm."),
    (12.2, "The crowned warrior leans back and hauls a red silk banner hand over hand. His elbows flex."),
    (14, "The queen lifts her gaze. Her eyes widen and a single tear rolls down her cheek."),
    (16.42, "The queen brings both hands together at her chest in prayer, turns her face upward and closes her eyes."),
    (18.67, "Eyes closed, the queen bows and lifts her joined hands toward her forehead, her earrings swing gently."),
    (20.35, "Blue skinned Krishna raises one arm and opens his palm in blessing. Golden light radiates from the fingers."),
    (24.3, "A crowned warrior strains, twists his torso and pulls a long red ribbon through his hands."),
    (26.12, "The queen raises her arms as an endless red silk ribbon sweeps around her. Her crimson sari remains in place."),
    (30.18, "The warrior pulls again and staggers, shoulders sinking, as silk piles up."),
    (32.6, "The exhausted warrior on the right drops to his knees. The fully dressed queen stands upright on the left."),
    (35.86, "The queen lowers her hands and lifts her chin, looking straight ahead, composed. Gold light brightens behind her.")
]


def timeline(source, lines):
    if "function queen(" in source and "function prince(" in source and "t<35.86" in source:
        cuts=COURT
    else:
        cuts=[]
        for i,line in enumerate(lines):
            a=0 if not i else round(line["start"]*24)
            b=round(lines[i+1]["start"]*24) if i+1<len(lines) else 960
            while a<b:
                cuts.append((a/24,line["text"]))
                a+=96
    starts=[round(t*24) for t,_ in cuts]+[960]
    return [(a,b,p) for (t,p),a,b in zip(cuts,starts,starts[1:]) if b>a]


def dimensions(vram):
    if vram>=22: return 1024,576
    if vram>=11: return 768,448
    if vram>=7: return 640,352
    return 512,288


def guides(source, shots, folder, w, h, model):
    from playwright.sync_api import sync_playwright
    tasks=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(chromium_sandbox=True,args=["--disable-gpu"])
        page=browser.new_page(offline=True)
        page.route("**/*",lambda r:r.abort())
        page.set_content('<canvas width="1280" height="720"></canvas>')
        page.add_script_tag(content=source)
        page.evaluate("CanvasRenderingContext2D.prototype.fillText=()=>{}")
        for i,(a,b,action) in enumerate(shots):
            prompt=("Hand drawn cinematic 2D cel animation. "+action+
                    " Expressive natural body movement with anticipation, follow through and a clear final pose. "
                    "Stable camera, clean ink outlines, warm dramatic lighting, consistent clothing and faces.")
            seed=7091+i
            frames=((b-a+7)//8)*8+1
            data=dict(first=a,stop=b,model=model,prompt=prompt,seed=seed,width=w,height=h,frames=frames)
            digest=hashlib.sha256((source+json.dumps(data)).encode()).hexdigest()[:12]
            base=folder/f"{i:02d}-{digest}"
            for k,ratio in enumerate((0,.5,1)):
                t=(a+1+(b-a-3)*ratio)/24
                if shots[0][2]==COURT[0][1]:
                    t=max(.34,min(39.12,t))
                url=page.evaluate("""t=>{draw(t);return document.querySelector('canvas').toDataURL()}""",t)
                Path(f"{base}-{k}.png").write_bytes(base64.b64decode(url.split(",")[1]))
            tasks.append(dict(data,base=base.name))
        browser.close()
    (folder/"shots.json").write_text(json.dumps(tasks,indent=2),encoding="utf8")
    return tasks


def bootstrap(vram):
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1")
    sys.path.insert(0,str(UI))
    import comfy.options
    saved=sys.argv
    try:
        sys.argv=["motion"]+(["--lowvram"] if vram<8 else [])
        comfy.options.enable_args_parsing()
        import comfy.cli_args
    finally:
        sys.argv=saved
    import torch
    if not torch.cuda.is_available():
        raise SystemExit("CUDA unavailable. Run python setup_motion.py on a CUDA machine.")
    import nodes
    import comfy.sd
    logging.basicConfig(level=logging.INFO)
    return torch


def generate(folder,tasks,model,vram):
    torch=bootstrap(vram)
    import comfy.sd as sd
    import comfy.model_management as mm
    import comfy.samplers
    from comfy_extras.nodes_lt import LTXVImgToVideo,LTXVAddGuide,LTXVCropGuides,LTXVConditioning
    from comfy_extras.nodes_custom_sampler import SamplerCustom
    from safetensors import safe_open
    with torch.inference_mode():
        print("Encoding shot directions locally",flush=True)
        clip=sd.load_clip([str(path(ENC))],clip_type=sd.CLIPType.LTXV)
        prompts=[clip.encode_from_tokens_scheduled(clip.tokenize(t["prompt"])) for t in tasks]
        del clip
        mm.unload_all_models()
        gc.collect()
        mm.soft_empty_cache()
        print("Loading",model,flush=True)
        with safe_open(str(path(model)),framework="pt") as f:
            cfg=json.loads(f.metadata()["config"])
        steps=cfg.get("allowed_inference_steps") or [1,.9937,.9875,.9812,.975,.9094,.725,.4219]
        sigmas=torch.tensor(steps+([0.] if steps[-1]!=0 else []),dtype=torch.float32)
        net,_,vae,_=sd.load_checkpoint_guess_config(str(path(model)),output_clip=False)
        sampler=comfy.samplers.sampler_object("euler")
        for task,cond in zip(tasks,prompts):
            start=time.monotonic()
            w,h,n=task["width"],task["height"],task["frames"]
            base=folder/task["base"]
            print("Animating",base.name,n,w,h,flush=True)
            def pose(k):
                bgr=cv.imread(f"{base}-{k}.png")
                rgb=cv.cvtColor(cv.resize(bgr,(w,h),interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB)
                return torch.from_numpy(rgb).float().unsqueeze(0)/255
            pos,neg=LTXVConditioning().append(cond,cond,24.)
            pos,neg,latent=LTXVImgToVideo().generate(pos,neg,pose(0),vae,w,h,n,1,1.)
            for k,idx in [(1,n//2),(2,n-1)]:
                pos,neg,latent=LTXVAddGuide().generate(pos,neg,vae,latent,pose(k),idx,.96)
            latent=SamplerCustom().sample(net,True,task["seed"],1.,pos,neg,sampler,sigmas,latent)[0]
            samples=LTXVCropGuides().crop(pos,neg,latent)[2]["samples"]
            if vram<7:
                out=vae.decode_tiled(samples,tile_x=10,tile_y=10,overlap=2,tile_t=4,overlap_t=1)
            else:
                out=vae.decode(samples)
            rgb=out.reshape(-1,h,w,3).clamp(0,1).mul(255).byte().cpu().numpy()
            if len(rgb)!=n or np.min(rgb.std(axis=(1,2,3)))<1:
                raise RuntimeError("Invalid video output: "+base.name)
            np.save(base.with_suffix(".partial.npy"),rgb)
            base.with_suffix(".partial.npy").replace(base.with_suffix(".npy"))
            cv.imwrite(str(base.with_suffix(".jpg")),np.hstack(rgb[::max(1,n//4)][:5])[:,:,::-1])
            print("Generated",base.name,round(time.monotonic()-start,1),"seconds",flush=True)
            del out,rgb,latent,samples


def export(job,folder,tasks,ff,audio,codec,portrait):
    name="motion-portrait" if portrait else "motion"
    tmp=job/(name+".partial.mp4")
    w,h=tasks[0]["width"],tasks[0]["height"]
    vf="scale=1080:608:flags=lanczos,pad=1080:1920:0:656" if portrait else "scale=1280:720:flags=lanczos"
    style="FontName=Arial,Bold=1,FontSize=15,Outline=1,Shadow=0,MarginV="+("60" if portrait else "20")
    vf+=",setsar=1,subtitles=video.en.srt:force_style='"+style+"'"
    cmd=[ff,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-",
         "-i",str(Path(audio).resolve()),"-vf",vf,"-af","apad","-t","40",*codec,"-pix_fmt","yuv420p",
         "-c:a","aac","-ac","2","-b:a","192k","-movflags","+faststart",tmp.name]
    with sp.Popen(cmd,cwd=job,stdin=sp.PIPE) as proc:
        for task in tasks:
            frames=np.load(folder/(task["base"]+".npy"),mmap_mode="r")
            count=task["stop"]-task["first"]
            for i in np.linspace(0,len(frames)-1,count).round().astype(int):
                proc.stdin.write(frames[i].tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Motion export failed")
    cap=cv.VideoCapture(str(tmp))
    count=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    cap.release()
    if count!=960:
        raise RuntimeError("Incomplete export")
    sp.run([ff,"-v","error","-xerror","-i",str(tmp),"-map","0:v","-map","0:a","-f","null","-"],check=True)
    tmp.replace(job/(name+".mp4"))
    print("Saved",job/(name+".mp4"))


def animate(job,source,lines,ff,audio,codec,portrait,requested):
    hw=detect()
    model=choose(hw,installed(),0,model=requested)
    folder=job/"motion"
    folder.mkdir(exist_ok=True)
    w,h=dimensions(hw.vram)
    print("Offline video model:",model,w,h,flush=True)
    tasks=guides(source,timeline(source,lines),folder,w,h,model)
    pending=[t for t in tasks if not (folder/(t["base"]+".npy")).exists()]
    if pending:
        generate(folder,pending,model,hw.vram)
    export(job,folder,tasks,ff,audio,codec,portrait)
