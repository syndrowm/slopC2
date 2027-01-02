import sys, os, math
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from disclaimer_card import text_layers, draw_bat, lerp

W,H=1280,800
F_NOS=os.path.join(ROOT,'media','fonts','Nosifer-Regular.ttf')
F_CREEP=os.path.join(ROOT,'media','fonts','Creepster-Regular.ttf')
F_SANS='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F_BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def bg():
    sw,sh=160,100
    im=Image.new('RGB',(sw,sh)); px=im.load()
    for y in range(sh):
        for x in range(sw):
            dx=(x-sw/2)/(sw*0.55); dy=(y-sh*0.46)/(sh*0.55)
            d=min(1.0,math.sqrt(dx*dx+dy*dy))
            px[x,y]=lerp((70,8,12),(8,3,5),d**1.5)
    return im.resize((W,H),Image.BICUBIC)

def fit_font(path, text, max_w, start):
    size=start
    while size>10:
        f=ImageFont.truetype(path,size)
        b=ImageDraw.Draw(Image.new('L',(10,10))).textbbox((0,0),text,font=f)
        if b[2]-b[0]<=max_w: return f,size
        size-=2
    return ImageFont.truetype(path,size),size

def make(out, subtitle, tagline, logo_size, sub_size):
    im=bg().convert('RGBA')
    # faint red glow center
    gl=Image.new('RGBA',(W,H),(255,60,20,0))
    gmask=Image.new('L',(W,H),0); dg=ImageDraw.Draw(gmask)
    dg.ellipse([W*0.12,H*0.18,W*0.88,H*0.82],fill=70)
    gmask=gmask.filter(ImageFilter.GaussianBlur(120))
    gl.putalpha(gmask); im.alpha_composite(gl)
    # bats
    d=ImageDraw.Draw(im)
    draw_bat(d,140,150,80,0.8); draw_bat(d,1130,170,95,0.55); draw_bat(d,1060,700,60,0.9); draw_bat(d,200,680,70,0.4)
    # logo in Nosifer with gradient/glow
    logo=text_layers(['DRACCULA'], F_NOS, logo_size, stroke=10, drips=False)
    # scale to fit width 1080
    if logo.width>1120:
        sc=1120/logo.width
        logo=logo.resize((int(logo.width*sc),int(logo.height*sc)),Image.LANCZOS)
    lx=(W-logo.width)//2; ly=int(H*0.20)
    im.alpha_composite(logo,(lx,ly))
    # subtitle in Creepster
    fsub,_=fit_font(F_CREEP, subtitle, 1000, sub_size)
    d=ImageDraw.Draw(im)
    sy=ly+logo.height+int(H*0.01)
    d.text((W//2,sy),subtitle,font=fsub,fill=(255,225,205,255),stroke_width=3,stroke_fill=(40,6,8,255),anchor='mm')
    # tagline
    ftag=ImageFont.truetype(F_SANS, 22)
    d.text((W//2,sy+int(H*0.085)),tagline,font=ftag,fill=(190,160,166,255),anchor='mm')
    im.convert('RGB').save(out)
    print('saved',out, logo.size, 'sub size', fsub.size)

make(os.path.join(ROOT,'media','intro.png'),
     'Linux · Windows · KCP/UDP',
     'static ELF + PE beacons · ChaCha20-Poly1305 · native Blood UI',
     150, 56)
make(os.path.join(ROOT,'media','outro.png'),
     'Linux · Windows',
     'teamserver · operator CLI · web UI · native pkg/ui console',
     120, 50)
