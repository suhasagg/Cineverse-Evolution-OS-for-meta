"""Operator-invoked private cinematic animatic rendering, with immutable manifest."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from .runtime import Invalid, string, integer, consent

FPS=24
MAX_FILE=128*1024*1024

def validate_manifest(raw):
    if not isinstance(raw,dict) or set(raw)!={"title","aspect_ratio","rights_confirmed","shots"}:
        raise Invalid("exact manifest fields required")
    title=string(raw["title"],120)
    consent(raw["rights_confirmed"])
    aspect=raw["aspect_ratio"]
    if aspect not in ("16:9","9:16"):
        raise Invalid("invalid aspect ratio")
    shots=raw["shots"]
    if not isinstance(shots,list) or not 1<=len(shots)<=6:
        raise Invalid("one to six shots required")
    checked=[]
    for shot in shots:
        if not isinstance(shot,dict) or set(shot)!={"prompt","seconds"}:
            raise Invalid("exact shot fields required")
        checked.append({"prompt":string(shot["prompt"],3000),"seconds":integer(shot["seconds"],2,10)})
    return {"title":title,"aspect_ratio":aspect,"rights_confirmed":True,"shots":checked}

def load_manifest(path):
    with open(path,"rb") as f:
        raw=f.read(32769)
    if len(raw)>32768:
        raise Invalid("manifest too large")
    return validate_manifest(json.loads(raw))

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(65536),b""):
            h.update(chunk)
    return h.hexdigest()

def offline_frame(i,path):
    # Original procedural composition, not an AI-generated image.
    w,h=480,270
    data=bytearray()
    for y in range(h):
        for x in range(w):
            sun=(x-(90+i*55)%w)**2+(y-80)**2<38**2
            horizon=190+int(13*((x//32+i)%3))
            data.extend((244,188,99) if sun else ((25+i*10,55,72) if y>horizon else (30+int(x*45/w),44+int(y*50/h),100+i*9)))
    path.write_bytes(("P6\n%d %d\n255\n"%(w,h)).encode()+data)

def run_tool(args,cwd,timeout=120):
    try:
        return subprocess.run(args,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,check=True,timeout=timeout)
    except (OSError,subprocess.SubprocessError):
        raise Invalid("media tool failed; verify local FFmpeg installation and input") from None

def render(manifest,destination,client=None,network_consent=False):
    m=validate_manifest(manifest)
    if client is not None:
        consent(network_consent)
    ffmpeg=shutil.which("ffmpeg")
    ffprobe=shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise Invalid("install ffmpeg and ffprobe")
    destination=Path(destination).resolve()
    if destination.exists():
        raise Invalid("destination must not exist")
    destination.parent.mkdir(parents=True,exist_ok=True)
    # Make a private sibling directory, publish only after validated complete output.
    with tempfile.TemporaryDirectory(prefix=".cineverse-",dir=destination.parent) as tmp:
        work=Path(tmp)
        bundle=work/"bundle"; bundle.mkdir(mode=0o700)
        width,height=(1280,720) if m["aspect_ratio"]=="16:9" else (720,1280)
        segments=[]
        for i,shot in enumerate(m["shots"]):
            frame=bundle/("shot-%02d.%s"%(i,"png" if client else "ppm"))
            if client:
                frame.write_bytes(client.image(shot["prompt"],m["aspect_ratio"],True))
            else:
                offline_frame(i,frame)
            segment=work/("segment-%02d.mp4"%i)
            vf=("scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,"
                "zoompan=z='min(zoom+0.0008,1.10)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=%d:s=%dx%d:fps=%d,"
                "format=yuv420p")%(width,height,width,height,shot["seconds"]*FPS,width,height,FPS)
            run_tool([ffmpeg,"-hide_banner","-loglevel","error","-nostdin","-y",
                "-protocol_whitelist","file,pipe","-i",str(frame),"-vf",vf,
                "-frames:v",str(shot["seconds"]*FPS),"-an","-c:v","libx264","-threads","2",
                "-preset","fast","-crf","23","-movflags","+faststart",str(segment)],work)
            segments.append({"file":segment.name,"seconds":shot["seconds"],"frame":frame.name,"sha256":sha(frame)})
        listing=work/"segments.txt"
        listing.write_text("".join("file '"+item["file"]+"'\n" for item in segments),encoding="utf-8")
        video=bundle/"film.mp4"
        run_tool([ffmpeg,"-hide_banner","-loglevel","error","-nostdin","-y","-f","concat","-safe","1",
             "-i",str(listing),"-c","copy","-movflags","+faststart",str(video)],work)
        info=json.loads(run_tool([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(video)],work,30).stdout)
        stream=next((s for s in info.get("streams",[]) if s.get("codec_type")=="video"),{})
        seconds=sum(s["seconds"] for s in m["shots"])
        if stream.get("codec_name")!="h264" or (stream.get("width"),stream.get("height"))!=(width,height) or abs(float(info["format"]["duration"])-seconds)>0.25 or not 0<video.stat().st_size<=MAX_FILE:
            raise Invalid("output verification failed")
        evidence={"mode":"muse-image-animatic" if client else "procedural-animatic",
            "human_review_required":True,"manifest":m,"shots":segments,"duration_seconds":seconds,
            "width":width,"height":height,"video_sha256":sha(video)}
        (bundle/"manifest.json").write_text(json.dumps(evidence,indent=2),encoding="utf-8")
        # Atomic rename within same filesystem. Exclusive destination reservation avoids overwrite.
        destination.mkdir(mode=0o700)
        try:
            os.replace(bundle,destination)
        except OSError:
            destination.rmdir()
            raise
    return evidence
