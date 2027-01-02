import math, random, subprocess, wave, struct, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H=1920,1080
FPS=30
DUR=1.2
NFR=round(DUR*FPS)

HERE=os.path.dirname(os.path.abspath(__file__))
FONT_DIR=os.path.join(HERE,'..','..','media','fonts')
F_CREEP=os.path.join(FONT_DIR,'Creepster-Regular.ttf')
F_NOS=os.path.join(FONT_DIR,'Nosifer-Regular.ttf')

def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))

def radial_bg():
    # build low-res radial gradient then upscale
    sw,sh=240,135
    im=Image.new('RGB',(sw,sh))
    px=im.load()
    cx,cy=sw*0.5, sh*0.46
    for y in range(sh):
        for x in range(sw):
            dx=(x-cx)/(sw*0.55); dy=(y-cy)/(sh*0.55)
            d=min(1.0, math.sqrt(dx*dx+dy*dy))
            # center dark blood red -> edge near black
            c0=(92,8,12); c1=(7,3,5)
            px[x,y]=lerp(c0,c1,d**1.4)
    im=im.resize((W,H),Image.BICUBIC)
    # subtle noise/fog
    noise=Image.effect_noise((W,H),18).convert('L').filter(ImageFilter.GaussianBlur(6))
    dark=Image.new('RGB',(W,H),(0,0,0))
    im=Image.composite(im,dark,noise.point(lambda v: 200+int(v*0.22)))
    return im

BG=radial_bg()

def draw_bat(d, cx, cy, size, flap):
    # simple bat silhouette: body + two wings; flap 0..1
    wing_y = cy - size*0.25*flap
    pts_l=[(cx,cy),(cx-size*0.35,cy-size*0.35),(cx-size*0.8,wing_y-size*0.25),(cx-size*0.55,cy+size*0.05),(cx-size*0.9,cy+size*0.35),(cx-size*0.4,cy+size*0.28),(cx,cy+size*0.18)]
    pts_r=[(cx,cy),(cx+size*0.35,cy-size*0.35),(cx+size*0.8,wing_y-size*0.25),(cx+size*0.55,cy+size*0.05),(cx+size*0.9,cy+size*0.35),(cx+size*0.4,cy+size*0.28),(cx,cy+size*0.18)]
    d.polygon(pts_l,fill=(5,2,4))
    d.polygon(pts_r,fill=(5,2,4))
    d.ellipse([cx-size*0.10,cy-size*0.16,cx+size*0.10,cy+size*0.18],fill=(5,2,4))
    # ears
    d.polygon([(cx-size*0.09,cy-size*0.13),(cx-size*0.15,cy-size*0.30),(cx-size*0.02,cy-size*0.16)],fill=(5,2,4))
    d.polygon([(cx+size*0.09,cy-size*0.13),(cx+size*0.15,cy-size*0.30),(cx+size*0.02,cy-size*0.16)],fill=(5,2,4))

def text_layers(lines, font_path, font_size, stroke=10, drips=False):
    font=ImageFont.truetype(font_path, font_size)
    # measure lines
    tmp=ImageDraw.Draw(Image.new('L',(10,10)))
    boxes=[tmp.textbbox((0,0),ln,font=font,stroke_width=stroke) for ln in lines]
    ws=[b[2]-b[0] for b in boxes]; hs=[b[3]-b[1] for b in boxes]
    line_h=max(hs)
    gap=int(font_size*0.12)
    total_h=line_h*len(lines)+gap*(len(lines)-1)
    maxw=max(ws)
    pad=80
    cw=maxw+pad*2; ch=total_h+pad*2
    # inner mask (no stroke) and stroke mask
    inner=Image.new('L',(cw,ch),0); outer=Image.new('L',(cw,ch),0)
    di=ImageDraw.Draw(inner); do=ImageDraw.Draw(outer)
    y=pad
    for ln,b,w,h in zip(lines,boxes,ws,hs):
        x=pad+(maxw-w)//2 - b[0]
        yy=y - b[1]
        di.text((x,yy),ln,font=font,fill=255)
        do.text((x,yy),ln,font=font,fill=255,stroke_width=stroke,stroke_fill=255)
        y+=line_h+gap
    # gradient fill
    grad=Image.new('RGB',(cw,ch))
    gp=grad.load()
    top=(255,224,120); mid=(255,132,28); bot=(232,28,34)
    for yy in range(ch):
        u=yy/ch
        if u<0.5: c=lerp(top,mid,u*2)
        else: c=lerp(mid,bot,(u-0.5)*2)
        for xx in range(cw):
            # slight horizontal variation
            v=(xx/cw-0.5)*0.10
            gp[xx,yy]=tuple(max(0,min(255,int(c[k]*(1+v)))) for k in range(3))
    # layers: shadow, glow, outline, fill
    shadow=Image.new('RGBA',(cw,ch),(0,0,0,0)); shadow.paste((40,2,4,220),(10,12),outer)
    glow_mask=inner.filter(ImageFilter.GaussianBlur(26))
    glow=Image.new('RGBA',(cw,ch),(255,40,20,0))
    glow.putalpha(glow_mask.point(lambda v: int(min(255,v*0.95))))
    # add second tighter orange glow
    glow2=Image.new('RGBA',(cw,ch),(255,140,30,0))
    glow2.putalpha(inner.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(min(255,v*0.6))))
    outline=Image.new('RGBA',(cw,ch),(16,3,4,255)); outline.putalpha(outer)
    # dark red rim just inside outline: draw stroke mask minus inner? just use outline dark
    fill=grad.convert('RGBA'); fill.putalpha(inner)
    # optional blood drips under baseline (for Creepster)
    drip_layer=Image.new('RGBA',(cw,ch),(0,0,0,0))
    if drips:
        dd=ImageDraw.Draw(drip_layer)
        rnd=random.Random(7)
        # find bottom of inner mask per column, add drips at random columns
        # sample columns where mask has text at bottom rows
        cols=[]
        for xx in range(0,cw,6):
            ys=[yy for yy in range(ch-1,0,-1) if inner.getpixel((xx,yy))>100]
            if ys: cols.append((xx,ys[0]))
        rnd.shuffle(cols)
        for xx,y0 in cols[:14]:
            L=rnd.randint(18,55)
            wd=rnd.choice([5,6,7])
            col=(150+rnd.randint(0,60),8,12,235)
            dd.rounded_rectangle([xx-wd//2,y0-4,xx+wd//2,y0+L],radius=wd//2,fill=col)
            dd.ellipse([xx-wd//2-1,y0+L-wd//2-1,xx+wd//2+1,y0+L+wd//2+1],fill=col)
    comp=Image.new('RGBA',(cw,ch),(0,0,0,0))
    comp.alpha_composite(glow)
    comp.alpha_composite(glow2)
    comp.alpha_composite(shadow)
    comp.alpha_composite(drip_layer)
    comp.alpha_composite(outline)
    comp.alpha_composite(fill)
    return comp

def make_card(font_path, font_size, lines, stroke, drips, scale=1.0, dx=0, dy=0, flash=0.0, tint=(255,40,20), glow_boost=1.0):
    base=BG.copy().convert('RGBA')
    # vignette / dark edges
    # draw bats
    d=ImageDraw.Draw(base)
    # subtle lightning tint
    if flash>0:
        fl=Image.new('RGBA',(W,H),(255,235,220,int(230*flash)))
        base.alpha_composite(fl)
    # bats positions (static per call but can animate externally)
    text_img=text_layers(lines, font_path, font_size, stroke=stroke, drips=drips)
    if glow_boost!=1.0:
        # brighten glow by re-compositing a copy blurred? keep simple
        pass
    # scale text around center
    tw,th=text_img.size
    if scale!=1.0:
        nw=max(1,int(tw*scale)); nh=max(1,int(th*scale))
        text_img=text_img.resize((nw,nh),Image.LANCZOS)
        tw,th=nw,nh
    x=(W-tw)//2+dx; y=(H-th)//2+dy
    base.alpha_composite(text_img,(x,y))
    return base.convert('RGB')

if __name__=='__main__':
    # candidate stills
    for name,fp,size,drips in [('creep',F_CREEP,200,True),('nos',F_NOS,150,False)]:
        im=make_card(fp,size,['FOR EDUCATIONAL','PURPOSES ONLY'],stroke=12 if name=='creep' else 8,drips=drips)
        # add bats
        d=ImageDraw.Draw(im)
        draw_bat(d,220,180,90,0.8); draw_bat(d,1700,220,110,0.6); draw_bat(d,1500,880,70,0.9); draw_bat(d,320,850,80,0.5)
        im.save(f'/tmp/card_{name}.png')
        print('saved',name)
