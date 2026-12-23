# -*- coding: utf-8 -*-
"""A/B 表情包 videos v2 — uses transparent GIF frames composited with PIL, piped to ffmpeg."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

MP4DIR = r"<COMFYUI_OUTPUT>\0、项目\1、表情包\1、白色猫娘NEKO\3、20261218_白色猫娘NEKO（240-240）MiniMaxH3，MP4版"
GIFDIR = r"<COMFYUI_OUTPUT>\0、项目\1、表情包\1、白色猫娘NEKO\4、20261218_白色猫娘NEKO（240-240）124帧MiniMaxH3，GIF版"
BASE = r"<COMFYUI_OUTPUT>\0、项目\3、视频\1、NEKO系列\2、表情包"
ADIR = os.path.join(BASE, "A_61张快闪合集_v1")
BDIR = os.path.join(BASE, "B_NEKO的一天_v1")
FC = r"C:\Windows\Fonts\msyhbd.ttc"; FE = r"C:\Windows\Fonts\arialbd.ttf"
W, H = 1920, 1080
BG = (22, 22, 26)
FG = (245, 245, 245); SUB = (150,150,150); ACC = (255,95,80)

LABELS = ["行吧","好耶","摸鱼","破防","稳了粉","稳了红","完了抱头","完了惊叫","稳了v2","行吧v3",
 "生气","疑惑","惊吓","晕","比心","害羞","花痴","睡觉","早安","无语",
 "求饶","嫌弃","加班","惊喜","思考","拒绝","偷看","得意","猫爪","要钱",
 "在吗","谢谢","告辞","加油","抱抱","鼓掌","晚安","收到","委屈","叹气",
 "等等","冲鸭","让开","变身","发呆","摸摸头","打哈欠","害怕","敬礼","撒娇",
 "大哈欠","逃跑","举手","戳戳","嘿嘿","嗯嗯","早安2","哦","哇","耶","好困"]
gifs = sorted([f for f in os.listdir(GIFDIR) if f.endswith(".gif")])
assert len(gifs)==61, len(gifs)

def ctext(dr, txt, font, y, fill=FG):
    b=dr.textbbox((0,0),txt,font=font); w=b[2]-b[0]
    dr.text(((W-w)/2-b[0], y-b[1]), txt, font=font, fill=fill)

def base_img():
    im=Image.new("RGB",(W,H),BG); return im, ImageDraw.Draw(im)

def encode_frames(bg_img, gif_path, dur, out, x, y, size, fps=24):
    """composite gif frames (alpha) over bg_img, pipe rawvideo to ffmpeg"""
    g=Image.open(gif_path); nf=getattr(g,"n_frames",1)
    n=round(dur*fps)
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s","%dx%d"%(W,H),"-r","%d"%fps,"-i","-","-c:v","libx264","-crf","18","-preset","fast",
         "-pix_fmt","yuv420p",out]
    p=subprocess.Popen(cmd, stdin=subprocess.PIPE)
    bg=bg_img.convert("RGBA")
    cur=-1; curfr=None
    for i in range(n):
        gi=min(nf-1, int((i/fps)/0.04))
        if gi!=cur:
            g.seek(gi); curfr=g.convert("RGBA").resize((size,size), Image.LANCZOS); cur=gi
        frame=bg.copy(); frame.alpha_composite(curfr,(x,y))
        p.stdin.write(frame.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    if p.returncode!=0: print("ffmpeg fail", out); sys.exit(1)

def still_shot(png, dur, out, fps=24):
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-framerate","24",
                    "-t",str(dur),"-i",png,"-c:v","libx264","-crf","18","-preset","fast",
                    "-pix_fmt","yuv420p","-r","24",out],check=True)

def concat_and_mux(dirp, shots, video_dur, bgm, out_name):
    lst=os.path.join(dirp,"concat_list.txt")
    with open(lst,"w",encoding="utf-8") as f:
        for s in shots: f.write("file '"+os.path.join(dirp,"shots",s).replace("\\","/")+"'\n")
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0",
                    "-i",lst,"-c","copy",os.path.join(dirp,"video_only.mp4")],check=True)
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",os.path.join(dirp,"video_only.mp4"),
                    "-i",bgm,"-filter_complex",
                    "[1:a]atrim=0:%s,asetpts=PTS-STARTPTS,afade=t=out:st=%s:d=0.6[a]"%(video_dur,video_dur-0.6),
                    "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","44100","-shortest",
                    os.path.join(dirp,out_name)],check=True)

def build_A():
    bgd=os.path.join(ADIR,"bg"); os.makedirs(bgd,exist_ok=True)
    shots=os.path.join(ADIR,"shots")
    if os.path.isdir(shots):
        for f in os.listdir(shots): os.remove(os.path.join(shots,f))
    else: os.makedirs(shots)
    # intro
    im,d=base_img(); ctext(d,"白猫表情包",ImageFont.truetype(FC,170),80)
    ctext(d,"61 张 · 一次看过瘾",ImageFont.truetype(FC,72),330,SUB)
    cell=180; gx=(W-3*cell)//2; gy=460
    for k in range(9):
        g=Image.open(os.path.join(GIFDIR,gifs[k])); g.seek(0)
        im.paste(g.convert("RGBA").resize((cell,cell)), (gx+(k%3)*cell, gy+(k//3)*cell), g.convert("RGBA").resize((cell,cell)))
    im.save(os.path.join(bgd,"intro.png"))
    for i,fn in enumerate(gifs,1):
        im,d=base_img()
        d.text((60,40),"NEKO 表情包",font=ImageFont.truetype(FC,42),fill=SUB)
        nb="%02d / 61"%i; f=ImageFont.truetype(FE,42); b=d.textbbox((0,0),nb,font=f)
        d.text((W-60-(b[2]-b[0]),40),nb,font=f,fill=SUB)
        ctext(d,"%02d  %s"%(i,LABELS[i-1]),ImageFont.truetype(FC,96),900)
        im.save(os.path.join(bgd,"%02d.png"%i))
    im,d=base_img()
    ctext(d,"收藏起来，慢慢用",ImageFont.truetype(FC,120),300)
    ctext(d,"关注 · 丿虎师傅",ImageFont.truetype(FC,96),500,ACC)
    ctext(d,"NEKO · WHITE CAT",ImageFont.truetype(FE,54),700,SUB)
    im.save(os.path.join(bgd,"outro.png"))
    still_shot(os.path.join(bgd,"intro.png"),4.0,os.path.join(shots,"00_intro.mp4"))
    for i in range(1,62):
        encode_frames(Image.open(os.path.join(bgd,"%02d.png"%i)), os.path.join(GIFDIR,gifs[i-1]),
                      1.0, os.path.join(shots,"%02d.mp4"%i), 650,170,620)
    still_shot(os.path.join(bgd,"outro.png"),4.0,os.path.join(shots,"99_outro.mp4"))
    names=["00_intro.mp4"]+["%02d.mp4"%i for i in range(1,62)]+["99_outro.mp4"]
    concat_and_mux(ADIR,names,69.0, r"<MUSIC_DIR>\1、シャイニングスター（诗步）.mp3","NEKO_表情包_61张快闪合集_v1.mp4")
    print("A done")

SCENES=[
 ("07:00","19_zaoan.gif","早安。今天也要加油。"),
 ("07:30","47_haqian.gif","好困……再睡五分钟。"),
 ("08:30","42_chongya.gif","冲鸭！"),
 ("09:00","01_xingba.gif","行吧。开始上班。"),
 ("10:30","25_sikao.gif","这个问题……让我想想。"),
 ("11:50","43_rangkai.gif","让开让开，饭来了。"),
 ("13:00","03_moyu.gif","摸会儿鱼，就一会儿。"),
 ("15:00","13_jingxia.gif","老板怎么在背后！"),
 ("15:01","21_qiurao.gif","我错了我错了。"),
 ("16:00","04_pofang.gif","破防了。"),
 ("17:30","40_tanqi.gif","唉……"),
 ("18:00","02_haoye.gif","下班！好耶！"),
 ("18:01","52_taopao.gif","跑，谁也别拦我。"),
 ("22:00","18_shuijiao.gif","睡觉了。"),
 ("23:00","37_wanan.gif","晚安，明天见。"),
]
def build_B():
    bgd=os.path.join(BDIR,"bg"); os.makedirs(bgd,exist_ok=True)
    shots=os.path.join(BDIR,"shots")
    if os.path.isdir(shots):
        for f in os.listdir(shots): os.remove(os.path.join(shots,f))
    else: os.makedirs(shots)
    im,d=base_img(); ctext(d,"NEKO 的一天",ImageFont.truetype(FC,160),330)
    ctext(d,"07:00 — 23:00",ImageFont.truetype(FE,80),600,SUB)
    im.save(os.path.join(bgd,"intro.png"))
    for i,(t,fn,line) in enumerate(SCENES,1):
        im,d=base_img()
        d.text((60,40),"NEKO 的一天",font=ImageFont.truetype(FC,42),fill=SUB)
        d.text((820,230),t,font=ImageFont.truetype(FE,128),fill=FG)
        d.text((820,420),line,font=ImageFont.truetype(FC,68),fill=FG)
        nb="%d / 15"%i; f=ImageFont.truetype(FE,40); b=d.textbbox((0,0),nb,font=f)
        d.text((W-60-(b[2]-b[0]),40),nb,font=f,fill=SUB)
        im.save(os.path.join(bgd,"%02d.png"%i))
    im,d=base_img(); ctext(d,"明天也要加油。",ImageFont.truetype(FC,130),340)
    ctext(d,"关注 · 丿虎师傅",ImageFont.truetype(FC,96),560,ACC)
    im.save(os.path.join(bgd,"outro.png"))
    still_shot(os.path.join(bgd,"intro.png"),4.0,os.path.join(shots,"00_intro.mp4"))
    for i in range(1,16):
        encode_frames(Image.open(os.path.join(bgd,"%02d.png"%i)), os.path.join(GIFDIR,SCENES[i-1][1]),
                      4.0, os.path.join(shots,"%02d.mp4"%i), 120,230,600)
    still_shot(os.path.join(bgd,"outro.png"),4.0,os.path.join(shots,"99_outro.mp4"))
    names=["00_intro.mp4"]+["%02d.mp4"%i for i in range(1,16)]+["99_outro.mp4"]
    concat_and_mux(BDIR,names,68.0, r"<MUSIC_DIR>\5、至福の隙間（アコースティック）.mp3","NEKO的一天_v1.mp4")
    print("B done")

build_A(); build_B()
