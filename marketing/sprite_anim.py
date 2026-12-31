import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from make_sprite import draw_sprite, W as SW, H as SH, S

SPR_W=SW*S; SPR_H=SH*S

# (start, end, x, y, pose, flip)
# for 'sit' y is the seat line (hip); for others y is the bottom of the sprite
PERCHES=[
 (0.55, 1.30, 1250, 330, 'stand', False),   # intro title
 (1.85, 3.25, 1200, 922, 'sit', True),      # full UI events panel top
 (3.80, 4.05, 1650, 480, 'sit', True),      # windows rows card top
 (4.60, 5.95, 1718, 670, 'sit', True),      # windows header output border
 (6.50, 9.15, 1550, 893, 'sit', True),      # sysinfo output bottom border
 (9.70, 11.45, 1718, 670, 'sit', True),     # gemini header output border
 (12.00, 13.75, 1550, 893, 'sit', True),    # output waiting
 (14.30, 16.55, 1550, 893, 'sit', True),    # linux result
 (17.10, 18.95, 1200, 922, 'sit', True),    # full UI events
 (19.50, 20.50, 1180, 280, 'stand', False), # outro title
]

# (t_start, dur, height, pose, dx)
ACTIONS=[
 (2.45, 0.34, 80, 'jump', 0),
 (5.20, 0.32, 65, 'jump', 0),
 (7.30, 0.36, 95, 'jump', 0),
 (8.30, 0.42, 140, 'cheer', 0),
 (10.60, 0.32, 60, 'jump', 0),
 (12.65, 0.32, 65, 'jump', 0),
 (13.25, 0.34, 85, 'jump', 0),
 (15.00, 0.36, 100, 'jump', 0),
 (15.80, 0.44, 155, 'cheer', 0),
 (17.70, 0.34, 85, 'jump', 0),
 (19.85, 0.40, 120, 'cheer', 0),
]

ANCHOR={'sit':27, 'jump':35, 'land':37, 'stand':38, 'cheer':38}

_cache={}
def get_sprite(pose, frame, flip, blink):
    key=(pose, frame%2, bool(flip), bool(blink))
    if key not in _cache:
        _cache[key]=draw_sprite(pose, frame%2, flip=bool(flip), blink=bool(blink))
    return _cache[key]

def _air(prev, nxt, t, f):
    px,py=prev; nx,ny=nxt
    u=(t-prev[2])/(nxt[0]-prev[2]) if False else 0.0
    return None

def state_at(t, f):
    # before first perch: fly in from bottom-left
    if t < PERCHES[0][0]:
        p=(-140.0,1120.0,0.0)
        n=PERCHES[0]
        u=max(0.0,min(1.0,t/n[0]))
        dx=n[2]-p[0]; dy=n[3]-p[1]
        arc=min(330.0,170.0+abs(dx)*0.13)
        x=p[0]+dx*u
        y=p[1]+dy*u-arc*4*u*(1-u)
        return dict(pose='jump',x=x,y=y,flip=(dx<0),frame=(f//4)%2,blink=False,
                    shadow_x=x,shadow_y=p[1]+dy*u,height=arc*4*u*(1-u))
    # inside a perch
    for (start,end,x,y,pose,flip) in PERCHES:
        if start<=t<=end:
            for (a0,adur,ah,apose,adx) in ACTIONS:
                a1=a0+adur
                if a0-0.07<=t<a0:
                    return dict(pose='land',x=x,y=y,flip=flip,frame=0,blink=False,
                                shadow_x=x,shadow_y=y,height=0)
                if a0<=t<a1:
                    u=(t-a0)/adur
                    ax=x+adx*u; h=ah*4*u*(1-u)
                    return dict(pose=apose,x=ax,y=y-h,flip=flip,frame=(f//4)%2,blink=False,
                                shadow_x=ax,shadow_y=y,height=h)
                if a1<=t<a1+0.08:
                    return dict(pose='land',x=x,y=y,flip=flip,frame=0,blink=False,
                                shadow_x=x,shadow_y=y,height=0)
            blink=(f%78) in (68,69,70,71) and pose in ('sit','stand')
            return dict(pose=pose,x=x,y=y,flip=flip,frame=(f//12)%2,blink=blink,
                        shadow_x=x,shadow_y=y,height=0)
    # between perches
    for i in range(len(PERCHES)-1):
        p=PERCHES[i]; n=PERCHES[i+1]
        if p[1]<t<n[0]:
            u=(t-p[1])/(n[0]-p[1])
            dx=n[2]-p[2]; dy=n[3]-p[3]
            arc=min(330.0,170.0+abs(dx)*0.13)
            x=p[2]+dx*u
            y=p[3]+dy*u-arc*4*u*(1-u)
            return dict(pose='jump',x=x,y=y,flip=(dx<0),frame=(f//4)%2,blink=False,
                        shadow_x=x,shadow_y=p[3]+dy*u,height=arc*4*u*(1-u))
    # after last
    start,end,x,y,pose,flip=PERCHES[-1]
    return dict(pose=pose,x=x,y=y,flip=flip,frame=(f//12)%2,blink=False,
                shadow_x=x,shadow_y=y,height=0)

def overlay_sprite(out, t, f):
    st=state_at(t,f)
    spr=get_sprite(st['pose'],st['frame'],st['flip'],st['blink'])
    top=int(round(st['y'] - ANCHOR[st['pose']]*S))
    left=int(round(st['x'] - SPR_W/2))
    # soft shadow
    h=st['height']
    sw=max(40,int(118-h*0.28)); sh=18
    alpha=int(max(0,95-h*0.28))
    if alpha>4:
        mask=Image.new('L',(sw,sh),0)
        ImageDraw.Draw(mask).ellipse([0,0,sw-1,sh-1],fill=alpha)
        out.paste((0,0,0),(int(round(st['shadow_x']-sw/2)), int(round(st['shadow_y']-sh/2))), mask)
    # paste sprite with clipping
    sx0=max(0,-left); sy0=max(0,-top)
    sx1=min(SPR_W, out.width-left); sy1=min(SPR_H, out.height-top)
    if sx1>sx0 and sy1>sy0:
        crop=spr.crop((sx0,sy0,sx1,sy1))
        out.paste(crop,(left+sx0, top+sy0), crop)
    return out
