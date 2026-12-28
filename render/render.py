import os, re, math, random, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx
from PIL import Image, ImageDraw, ImageFont
from script import S, SOURCES

W,H,FPS,SR = 1920,1080,30,44100
TTS = os.environ.get("TTS_DIR","tts/vits-piper-fr_FR-siwis-medium")
OUT = os.environ.get("OUT","documentaire-maes.mp4")
FONT = os.environ.get("FONT","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
RED,GOLD,WHITE,GREY = (214,40,40),(232,184,75),(245,245,240),(140,145,155)
F = lambda n: ImageFont.truetype(FONT,n)

# ---------- voix ----------
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f"{TTS}/fr_FR-siwis-medium.onnx",
    tokens=f"{TTS}/tokens.txt", data_dir=f"{TTS}/espeak-ng-data"), num_threads=4)))
def say(t):
    t = t.replace("Maes","Maèss").replace("SNEP","snep")
    a = tts.generate(t, speed=1.02); x = np.array(a.samples,dtype=np.float32)
    nz = np.where(np.abs(x)>0.01)[0]; x = x[max(nz[0]-200,0):nz[-1]+600]
    n = int(len(x)*SR/a.sample_rate)
    return np.interp(np.linspace(0,len(x)-1,n), np.arange(len(x)), x)

voice=[np.zeros(int(.4*SR))]; timing=[]; t=.4
for text,_ in S:
    x = say(text); gap = np.zeros(int(.22*SR))
    d = (len(x)+len(gap))/SR; timing.append((t,t+d)); t+=d; voice += [x,gap]
voice.append(np.zeros(int(4*SR))); voice=np.concatenate(voice)
END = len(voice)/SR; voice *= .89/np.abs(voice).max()

# ---------- musique originale (synthèse) ----------
rng=np.random.default_rng(7); n=len(voice); tt=np.arange(n)/SR
music=np.zeros(n); beat=60/76
chords=[(55,82.4,130.8),(43.65,87.3,130.8),(49,73.4,116.5),(41.2,82.4,123.5)]
step=int(beat*8*SR)
for i in range(0,n,step):
    seg=tt[i:i+step]-tt[i]; L=len(seg)
    env=np.minimum(1,seg/1.5)*np.minimum(1,(L/SR-seg)/1.5)
    for f in chords[(i//step)%4]:
        music[i:i+L]+=env*(np.sin(2*np.pi*f*seg)+.5*np.sin(2*np.pi*f*1.004*seg*2)*.5)*.22
for k in range(int(END/beat)):
    i=int(k*beat*SR); seg=np.arange(min(int(.35*SR),n-i))/SR
    if k%2==0: music[i:i+len(seg)]+=.55*np.sin(2*np.pi*(45+60*np.exp(-seg*30))*seg)*np.exp(-seg*11)
    j=int((k+.5)*beat*SR); h=np.arange(max(0,min(int(.06*SR),n-j)))/SR
    music[j:j+len(h)]+=.08*rng.standard_normal(len(h))*np.exp(-h*90)
music*=np.minimum(1,tt/2)*np.minimum(1,(END-tt)/3); music/=np.abs(music).max()
mix=voice+.17*music; mix*=.95/np.abs(mix).max()
sf.write("mix.wav",mix,SR)

# ---------- visuels ----------
def fit(d,text,maxw,size):
    while d.textlength(text,font=F(size))>maxw and size>30: size-=4
    return F(size)
def center(d,y,text,size,fill,maxw=1600,x=W//2):
    d.text((x,y),text,font=fit(d,text,maxw,size),fill=fill,anchor="mm")
PLACES={"PARIS":(700,190),"SEVRAN":(770,160),"VILLEPINTE":(830,135),"AULNAY":(790,185),
 "TANGER":(560,430),"CASABLANCA":(520,500),"MARRAKECH":(555,570),"DUBAÏ":(1450,500)}
def plate(kind,title,sub,i):
    r=random.Random(i*31+5)
    base=[(14,16,22),(22,12,14),(10,20,24),(20,18,12)][i%4]
    im=Image.new("RGB",(W,H),base); d=ImageDraw.Draw(im,"RGBA")
    for x in range(-H,W,90 if i%2 else 130):
        d.line([(x,0),(x+H*(1 if i%3 else 0),H)],fill=(255,255,255,9),width=2)
    for _ in range(14):
        x,y=r.randrange(W),r.randrange(H); d.rectangle([x,y,x+r.randrange(40,260),y+4],fill=(255,255,255,18))
    acc=RED if i%2==0 else GOLD
    if kind=="big":
        x=W//2; d.rectangle([x-110,150,x+110,164],fill=acc)
        center(d,330,title,200,WHITE); center(d,500,sub,58,acc)
    elif kind=="date":
        d.rectangle([180,150,1740,560],outline=acc,width=6)
        center(d,330,title,190,WHITE,1460); center(d,490,sub,56,GREY,1460)
    elif kind=="stat":
        d.ellipse([W//2-330,20,W//2+330,680],outline=acc+(110,),width=10)
        d.arc([W//2-290,60,W//2+290,640],-90,-90+r.randrange(160,330),fill=acc,width=26)
        center(d,320,title,190,WHITE,540); center(d,470,sub,44,acc,500)
    elif kind=="doc":
        d.rectangle([430,90,1490,610],fill=(232,226,210)); d.rectangle([430,90,1490,170],fill=acc)
        center(d,130,"DOSSIER — RECONSTITUTION SYMBOLIQUE",36,(15,15,15),1000)
        center(d,300,title,110,(20,20,20),960); center(d,410,sub,48,(80,70,60),960)
        for y in (480,525,570): d.rectangle([520,y,520+r.randrange(500,880),y+18],fill=(40,40,40))
    elif kind=="stamp":
        s=Image.new("RGBA",(1500,360),(0,0,0,0)); e=ImageDraw.Draw(s)
        e.rectangle([10,10,1490,350],outline=acc,width=18)
        center(e,150,title,120,acc,1400,750); center(e,265,sub,46,WHITE,1400,750)
        s=s.rotate(r.choice([-5,-3,3,5]),expand=True,resample=Image.BICUBIC)
        im.paste(s,((W-s.width)//2,340-s.height//2),s)
    elif kind=="map":
        for x in range(200,1750,110): d.line([(x,60),(x,660)],fill=(255,255,255,22))
        for y in range(60,661,100): d.line([(200,y),(1750,y)],fill=(255,255,255,22))
        for p in PLACES.values(): d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],fill=GREY)
        px,py=PLACES[title]
        for k,a in ((70,60),(42,130),(16,255)): d.ellipse([px-k,py-k,px+k,py+k],fill=RED+(a,))
        lx=1180 if px<1000 else 800
        d.line([(px,py),(lx,330)],fill=acc,width=4)
        d.rectangle([lx-330,260,lx+330,440],fill=(0,0,0,210),outline=acc,width=4)
        center(d,320,title,80,WHITE,600,lx); center(d,395,sub,38,acc,600,lx)
        center(d,690,"schéma non à l'échelle",24,GREY)
    elif kind=="timeline":
        years=["2018","2020","2022","2024","2025","2026"]
        d.line([(200,420),(1720,420)],fill=GREY,width=8)
        for k,y in enumerate(years):
            x=240+k*288; on=y==title; rr=34 if on else 16
            d.ellipse([x-rr,420-rr,x+rr,420+rr],fill=acc if on else GREY)
            center(d,500,y,56 if on else 40,WHITE if on else GREY,250,x)
            if on: center(d,290,sub,76,WHITE,760,min(max(x,480),1440))
    d.text((60,H-62),"RAP DÉCLASSIFIÉ",font=F(32),fill=acc)
    d.text((W-60,H-62),"Visuels originaux — illustrations symboliques",font=F(24),fill=GREY,anchor="ra")
    return im

# ---------- découpage : un plan toutes les ~1,5 s ----------
shots=[]
for (a,b),(text,vis) in zip(timing,S):
    k=max(1,round((b-a)/1.5))
    for j in range(k):
        shots.append((a+(b-a)*j/k, a+(b-a)*(j+1)/k, vis[min(j*len(vis)//k,len(vis)-1)] if k>=len(vis) else vis[j], j))
shots[0]=(0,)+shots[0][1:]

def chunks(text):  # sous-titres : jamais à cheval sur deux phrases
    out=[]
    for sent in re.split(r"(?<=[.?!]) +",text):
        cur=""
        for w in sent.split():
            if len(cur)+len(w)>34 and cur and w not in ("?",":","!"): out.append(cur); cur=w
            else: cur=(cur+" "+w).strip()
        out.append(cur)
    return out
subs=[]
for (a,b),(text,_) in zip(timing,S):
    c=chunks(text); tot=sum(map(len,c)); x=a
    for p in c: y=x+(b-a)*len(p)/tot; subs.append((x,y,p)); x=y

def subtitle(im,p):
    d=ImageDraw.Draw(im,"RGBA"); f=fit(d,p,1680,74); w=d.textlength(p,font=f)
    d.rounded_rectangle([W/2-w/2-30,760,W/2+w/2+30,890],18,fill=(0,0,0,190))
    d.text((W//2,825),p,font=f,fill=WHITE,anchor="mm",stroke_width=2,stroke_fill=(0,0,0))

cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-i","mix.wav","-c:v","libx264","-preset","medium","-crf","23","-pix_fmt","yuv420p",
 "-c:a","aac","-b:a","160k","-ar","48000","-shortest","-movflags","+faststart",OUT]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
cache=None; key=None; si=0; ui=0
outro=plate("big","RAP DÉCLASSIFIÉ","Présomption d'innocence pour les faits non jugés",2)
ImageDraw.Draw(outro).text((W//2,800),SOURCES,font=F(30),fill=GREY,anchor="mm")
for fr in range(int(END*FPS)):
    t=fr/FPS
    while si<len(shots)-1 and t>=shots[si][1]: si+=1
    a,b,(kind,title,sub),j=shots[si]
    if key!=si: cache=plate(kind,title,sub,si); key=si
    if t>=timing[-1][1]: frame=outro.copy()
    else:
        u=min(max((t-a)/(b-a),0),1); z=1+.06*(u if si%2 else 1-u)
        cw,ch=W/z,H/z; dx=(W-cw)*(.5); dy=(H-ch)*.4
        frame=cache.resize((W,H),Image.BILINEAR,box=(dx,dy,dx+cw,dy+ch))
        while ui<len(subs)-1 and t>=subs[ui][1]: ui+=1
        if subs[ui][0]<=t<subs[ui][1]: subtitle(frame,subs[ui][2])
    p.stdin.write(frame.tobytes())
p.stdin.close(); assert p.wait()==0
print(f"OK {OUT} durée={END:.1f}s plans={len(shots)}")
