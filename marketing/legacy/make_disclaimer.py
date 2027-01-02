import sys, math, random, subprocess, wave, struct
import os
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from disclaimer_card import BG, text_layers, draw_bat, lerp
import numpy as np

W,H,FPS=1920,1080,30
DUR=1.2; NFR=round(DUR*FPS)
F_NOS=os.path.join(ROOT,'media','fonts','Nosifer-Regular.ttf')

text_img=text_layers(['FOR EDUCATIONAL','PURPOSES ONLY'], F_NOS, 136, stroke=8, drips=False)
TW,TH=text_img.size
print('text size',TW,TH)

# pulsing radial glow behind text
def make_glow():
    sw,sh=240,135
    im=Image.new('L',(sw,sh),0); px=im.load()
    cx,cy=sw*0.5,sh*0.48
    for y in range(sh):
        for x in range(sw):
            dx=(x-cx)/(sw*0.5); dy=(y-cy)/(sh*0.5)
            d=min(1.0,math.sqrt(dx*dx+dy*dy))
            px[x,y]=int(max(0,1.0-d)**1.8*255)
    im=im.resize((W,H),Image.BICUBIC)
    layer=Image.new('RGBA',(W,H),(255,70,20,0)); layer.putalpha(im)
    return layer
GLOW=make_glow()

# impact audio
def make_impact():
    SR=44100; N=int(SR*DUR); rng=np.random.default_rng(13)
    t=np.arange(N)/SR
    sig=np.zeros(N)
    # deep boom
    f=34+70*np.exp(-t*9)
    ph=2*np.pi*np.cumsum(f)/SR
    boom=np.sin(ph)*np.exp(-t*4.2)*(1-np.exp(-t*600))*0.85
    sig+=boom
    # thunder crack + rumble
    n=rng.standard_normal(N)
    crack=n*np.exp(-t*11)*(1-np.exp(-t*900))*0.35
    # highpass-ish crack
    crack=crack - 0.6*np.concatenate(([0.0],crack[:-1]))
    sig+=crack
    # low rumble
    X=np.fft.rfft(n); fr=np.fft.rfftfreq(N,1/SR); X*=1.0/(1.0+(fr/120.0)**2); rum=np.fft.irfft(X,N)
    sig+=rum/np.max(np.abs(rum))*np.exp(-t*2.6)*0.45
    # eerie detuned organ/bell chord (minor 2nd + tritone)
    chord=0.0
    for freq,amp in [(73.4,0.5),(146.8,0.45),(155.6,0.35),(220.0,0.30),(233.1,0.28),(311.1,0.22),(466.2,0.15)]:
        trem=1+0.25*np.sin(2*np.pi*(4.5+freq*0.01)*t)
        chord+=amp*np.sin(2*np.pi*freq*t)*trem
    chord*=np.exp(-t*2.0)*(1-np.exp(-t*160))
    sig+=chord*0.16
    # riser into cut
    riser_t=np.clip((t-0.85)/0.35,0,1)
    rf=200+1400*riser_t
    riser=np.sin(2*np.pi*np.cumsum(rf)/SR)*riser_t**2*np.clip((1.2-t)/0.05,0,1)
    sig+=riser*0.12
    # master
    sig*=np.clip(t/0.002,0,1)
    sig*=np.clip((DUR-t)/0.05,0,1)
    peak=np.max(np.abs(sig)); sig=sig/peak*0.88
    stereo=np.stack([sig,sig],axis=1)
    data=(np.clip(stereo,-1,1)*32767).astype(np.int16)
    with wave.open('/tmp/impact.wav','w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
make_impact()

def frame_img(f):
    t=f/FPS
    im=BG.copy().convert('RGBA')
    # pulsing glow behind text
    g=GLOW.copy()
    pulse=0.55+0.45*math.sin(2*math.pi*4.0*t+0.6)
    g.putalpha(g.getchannel('A').point(lambda v:int(min(255,v*(0.35+0.35*pulse)))))
    im.alpha_composite(g)
    # lightning flash
    flash=0.0; col=(255,225,200)
    if f<3: flash=0.70*(1-f/3.0)
    elif f in (12,13): flash=(0.35 if f==12 else 0.18); col=(255,90,40)
    elif f in (25,26): flash=(0.30 if f==25 else 0.15); col=(255,90,40)
    elif f>=NFR-2: flash=(0.20 if f==NFR-2 else 0.45); col=(255,90,40)
    if flash>0:
        im.alpha_composite(Image.new('RGBA',(W,H),(col[0],col[1],col[2],int(200*flash))))
    # bats (behind text)
    d=ImageDraw.Draw(im)
    bats=[
        (-120+t*520, 150+35*math.sin(2*math.pi*1.2*t), 95, 0.0),
        (W+80-t*480, 210+40*math.sin(2*math.pi*1.0*t+1.2), 110, 1.1),
        (W*0.82-t*260, 820+30*math.sin(2*math.pi*1.4*t+2.0), 75, 2.3),
        (180+t*220, 860+25*math.sin(2*math.pi*1.1*t+0.4), 80, 3.0),
    ]
    for bx,by,bs,ph in bats:
        flap=0.5+0.5*math.sin(2*math.pi*6.0*t+ph)
        draw_bat(d,bx,by,bs,flap)
    # text slam / shake / wobble
    if t<0.10:
        u=t/0.10
        e=1-(1-u)**3
        scale=1.26-0.26*e
    else:
        scale=1.0+0.012*math.sin(2*math.pi*3.0*t)
    # screen shake decaying
    amp=max(0.0, 16.0*(1-t/0.28))
    jitter=1.5
    dx=amp*math.sin(t*95.0)+jitter*math.sin(t*61.0)
    dy=amp*math.cos(t*83.0)+jitter*math.cos(t*47.0)
    angle=1.4*math.sin(t*21.0) if t>0.10 else 0.0
    ti=text_img
    if abs(angle)>0.01:
        ti=ti.rotate(angle, resample=Image.BICUBIC, expand=True)
    if abs(scale-1.0)>0.001:
        nw=max(1,int(ti.width*scale)); nh=max(1,int(ti.height*scale))
        ti=ti.resize((nw,nh), Image.LANCZOS)
    # brightness flicker
    flick=1.0
    if f in (17,18,29): flick=0.82
    else: flick=1.0+0.06*math.sin(2*math.pi*7.0*t)
    ti=ImageEnhance.Brightness(ti).enhance(flick)
    x=(W-ti.width)//2+int(round(dx)); y=(H-ti.height)//2+int(round(dy))
    im.alpha_composite(ti,(x,y))
    # dark vignette edges
    return im.convert('RGB')

# encode disclaimer.mp4
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
     '-i','/tmp/impact.wav','-t',f'{DUR:.3f}',
     '-c:v','libx264','-preset','medium','-crf','19','-profile:v','high','-level','4.0','-pix_fmt','yuv420p','-r',str(FPS),
     '-c:a','aac','-b:a','192k','-ar','44100','-ac','2','-movflags','+faststart','/tmp/disclaimer.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in range(NFR):
    im=frame_img(f)
    p.stdin.write(im.tobytes())
    if f in (0,3,8,15,25,33): im.save(f'/tmp/disc_{f:02d}.png')
p.stdin.close(); rc=p.wait(); print('ffmpeg rc',rc)
