# -*- coding: utf-8 -*-
"""Build WHITE CAT 180s v1 (137 BPM / 411 beats / 4320 frames)."""
import os, json, subprocess, sys, glob
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = r"<TELA_ROOT>\output\wc240"
SRC = r"<COMFYUI_OUTPUT>\8、Qwen-Image 2.1（GGUF Q4）\1、2次元\03、分镜\2026-12-18-NEKO"
BUILD = os.path.join(BASE, "build")
os.makedirs(BUILD, exist_ok=True)

shots = json.load(open(os.path.join(BASE, "shots_240.json"), encoding="utf-8"))

def run(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if r.returncode != 0:
        print("FFMPEG FAIL", args[-1]); print(r.stderr[-1200:]); sys.exit(1)

def zoom_still(sid, png, n, out, dz):
    z = "1+%s*on/%d" % (dz, n) if dz > 0 else "1"
    vf = ("scale=1408:2112,zoompan=z='%s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          ":d=%d:s=704x1056:fps=24,format=yuv420p" % (z, n))
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",png,"-vf",vf,
         "-frames:v",str(n),"-c:v","libx264","-crf","16","-preset","fast",out])

# ---------- FX (A01 -> A02 letters fly) 21 frames ----------
def build_fx(n):
    a1 = np.asarray(Image.open(os.path.join(SRC,"A01.png")).convert("RGB")).copy()
    A2 = Image.open(os.path.join(SRC,"A02.png")).convert("RGB")
    a2 = np.asarray(A2).copy()
    H, W = a1.shape[:2]
    g1 = a1.mean(axis=2); m1 = g1 < 150
    lab, _ = ndimage.label(m1); objs = ndimage.find_objects(lab)
    letters=[]
    for i,sl in enumerate(objs,1):
        if int((lab[sl]==i).sum()) < 2000: continue
        y0,y1=sl[0].start,sl[0].stop; x0,x1=sl[1].start,sl[1].stop
        letters.append((i,x0,y0,x1,y1))
    rowA=sorted([L for L in letters if L[2]<780], key=lambda L:L[1])
    rowB=sorted([L for L in letters if L[2]>=780], key=lambda L:L[1])
    tgt_white=[(98,600,164,690),(168,600,209,690),(216,600,233,690),(236,600,276,690),
               (279,600,314,690),(338,600,379,690),(382,600,427,690),(426,600,464,690)]
    tgt_neko=[(101,707,122,739),(127,707,143,739),(147,707,167,739),(169,707,190,739)]
    pieces=[]
    for L,T in list(zip(rowA,tgt_white))+list(zip(rowB,tgt_neko)):
        i,x0,y0,x1,y1=L
        crop=a1[y0:y1,x0:x1].copy(); mm=(lab[y0:y1,x0:x1]==i)
        pieces.append(dict(img=Image.fromarray(np.dstack([crop,(mm*255).astype(np.uint8)])), src=(x0,y0,x1,y1), dst=T))
    bg1=a1.copy(); bg1[m1]=255
    bg2=a2.copy()
    for (x0,y0,x1,y1) in tgt_white+tgt_neko: bg2[y0:y1,x0:x1]=255
    BG1=Image.fromarray(bg1); BG2=Image.fromarray(bg2)
    def comp(fi, scr, fly):
        base=(BG1 if fly<=0 else Image.blend(BG1,BG2,min(1.0,fly))).copy()
        rng=np.random.default_rng(1500+fi) if scr>0 else None
        for p in pieces:
            x0,y0,x1,y1=p["src"]; X0,Y0,X1,Y1=p["dst"]
            scx=(x0+x1)/2; scy=(y0+y1)/2; sw=x1-x0; sh=y1-y0
            dcx=(X0+X1)/2; dcy=(Y0+Y1)/2; dw=X1-X0; dh=Y1-Y0
            if fly>0:
                e=fly*fly*(3-2*fly); cx=scx+(dcx-scx)*e; cy=scy+(dcy-scy)*e
                w=sw+(dw-sw)*e; hh=sh+(dh-sh)*e; ang=0
            else:
                cx,cy,w,hh,ang=scx,scy,sw,sh,0
            if scr>0 and rng is not None:
                cx+=float(rng.normal(0,22*scr)); cy+=float(rng.normal(0,22*scr))
                w*=1+float(rng.normal(0,0.06*scr)); hh*=1+float(rng.normal(0,0.06*scr)); ang=float(rng.normal(0,7*scr))
            im=p["img"].resize((max(1,int(w)),max(1,int(hh))), Image.LANCZOS)
            if abs(ang)>0.01: im=im.rotate(ang, resample=Image.BICUBIC, expand=True)
            base.paste(im,(int(round(cx-im.width/2)),int(round(cy-im.height/2))),im)
        return base
    frames=[]
    nscr=5; nfly=n-5-4; blend=3
    for k in range(n):
        if k < nscr: fr=comp(k,1.0,0)
        elif k < nscr+nfly: fr=comp(k,0.0,(k-nscr)/nfly)
        else:
            a=(k-nscr-nfly+1)/(blend+1)
            fr=Image.blend(frames[-1], A2, min(1.0,a))
            fr=fr if isinstance(fr,Image.Image) else Image.fromarray(fr)
        frames.append(fr if isinstance(fr,Image.Image) else Image.fromarray(fr))
    d=os.path.join(BASE,"fx_frames"); os.makedirs(d,exist_ok=True)
    for i,fr in enumerate(frames):
        fr.resize((704,1056), Image.LANCZOS).save(os.path.join(d,"f%03d.png"%i))
    run(["ffmpeg","-y","-hide_banner","-loglevel","error","-framerate","24","-i",os.path.join(d,"f%03d.png"),
         "-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p",os.path.join(BUILD,"FX.mp4")])
    print("FX built", n)

# ---------- build shots ----------
for sh in shots:
    sid=sh["id"]; kind=sh["kind"]; n=sh["frames"]; out=os.path.join(BUILD, sid+".mp4")
    if kind=="fx":
        build_fx(n); continue
    if kind=="still":
        png=os.path.join(SRC, sid+".png")
        dz = 0.0 if sid=="A01" else (0.03 if sid=="A02" else 0.10)
        zoom_still(sid, png, n, out, dz)
    elif kind=="dyn":
        clip=os.path.join(BASE, sid+".mp4")
        if not os.path.exists(clip):
            print("MISSING dyn", sid); continue
        run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",clip,"-frames:v",str(n),"-an",
             "-vf","scale=704:1056","-r","24","-c:v","libx264","-crf","16","-preset","fast",
             "-pix_fmt","yuv420p", out])
    else:
        print("unknown kind", kind)
    print("built", sid, n, flush=True)

# concat list
lines=[]
for sh in shots:
    p=os.path.join(BUILD, sh["id"]+".mp4")
    lines.append("file '"+p.replace("\\","/")+"'")
open(os.path.join(BASE,"concat_list.txt"),"w",encoding="utf-8").write("\n".join(lines)+"\n")
print("list written", len(lines))
