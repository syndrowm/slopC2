from PIL import Image, ImageDraw

# palette
OUT=(16,10,14,255)
RED=(255,77,77,255)
DRED=(168,36,42,255)
PINK=(255,150,150,255)
SKIN=(242,207,186,255)
SKIN_SH=(196,148,128,255)
VIS=(18,18,26,255)
CYAN=(214,246,255,255)
PANTS=(30,30,42,255)
SHOE=(238,238,246,255)
LAP=(42,42,56,255)
SCR=(255,96,96,255)
SCR2=(255,176,140,255)
GOLD=(255,214,102,255)

W,H=32,38
S=4

def rect(d,x0,y0,x1,y1,c): d.rectangle([x0,y0,x1,y1],fill=c)
def px(d,x,y,c): d.point((x,y),fill=c)
def thick_line(d,p0,p1,w_out,w_in,c_out,c_in):
    d.line([p0,p1],fill=c_out,width=w_out)
    d.line([p0,p1],fill=c_in,width=w_in)

def draw_sprite(pose='stand', frame=0, flip=False, blink=False):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im)
    bob=0
    if pose in ('stand','sit'):
        bob = 1 if frame%2 else 0
    if pose=='cheer':
        bob = 0 if frame%2 else 1
    if pose=='land':
        bob = 2
    dy=bob

    # ---- backpack / closed laptop on back (jump/cheer/land) ----
    if pose in ('jump','cheer','land'):
        rect(d,3,17+dy,8,25+dy,OUT)
        rect(d,4,18+dy,7,24+dy,LAP)
        rect(d,4,19+dy,7,20+dy,RED)
        px(d,5,22+dy,GOLD)

    # ---- legs / shoes ----
    if pose=='sit':
        # legs dangle below seat line (seat at y=27)
        sw=1 if frame%2 else 0
        for sx0,sx1,dx in ((11,15,-sw),(17,21,sw)):
            rect(d,sx0,27,sx1,34,OUT)
            rect(d,sx0+1,28,sx1-1,33,PANTS)
            # shoes
            rect(d,sx0-1+dx,34,sx1+1+dx,37,OUT)
            rect(d,sx0+dx,35,sx1+dx,36,SHOE)
            px(d,sx0+1+dx,36,RED); px(d,sx0+2+dx,36,RED)
    elif pose=='jump':
        # tucked/spread legs
        thick_line(d,(12,27),(8,32),5,3,OUT,PANTS)
        thick_line(d,(20,27),(24,32),5,3,OUT,PANTS)
        # shoes
        rect(d,5,31,11,35,OUT); rect(d,6,32,10,34,SHOE); px(d,7,34,RED); px(d,8,34,RED)
        rect(d,21,31,27,35,OUT); rect(d,22,32,26,34,SHOE); px(d,23,34,RED); px(d,24,34,RED)
    elif pose=='land':
        # crouched wide legs
        rect(d,9,28,15,35,OUT); rect(d,10,29,14,34,PANTS)
        rect(d,17,28,23,35,OUT); rect(d,18,29,22,34,PANTS)
        rect(d,8,34,15,37,OUT); rect(d,9,35,14,36,SHOE); px(d,11,36,RED); px(d,12,36,RED)
        rect(d,17,34,24,37,OUT); rect(d,18,35,23,36,SHOE); px(d,20,36,RED); px(d,21,36,RED)
    elif pose=='cheer':
        # slightly apart
        rect(d,10,27,14,34,OUT); rect(d,11,28,13,33,PANTS)
        rect(d,18,27,22,34,OUT); rect(d,19,28,21,33,PANTS)
        rect(d,9,34,15,37,OUT); rect(d,10,35,14,36,SHOE); px(d,12,36,RED); px(d,13,36,RED)
        rect(d,17,34,23,37,OUT); rect(d,18,35,22,36,SHOE); px(d,19,36,RED); px(d,20,36,RED)
    else: # stand/idle
        rect(d,11,27,15,34,OUT); rect(d,12,28,14,33,PANTS)
        rect(d,17,27,21,34,OUT); rect(d,18,28,20,33,PANTS)
        rect(d,10,34,16,37,OUT); rect(d,11,35,15,36,SHOE); px(d,12,36,RED); px(d,13,36,RED)
        rect(d,16,34,22,37,OUT); rect(d,17,35,21,36,SHOE); px(d,18,36,RED); px(d,19,36,RED)

    # ---- torso ----
    rect(d,9,15+dy,23,27+dy,OUT)
    rect(d,10,16+dy,22,26+dy,RED)
    rect(d,20,17+dy,22,25+dy,DRED)
    rect(d,11,17+dy,12,18+dy,PINK)
    # pocket
    rect(d,13,22+dy,19,24+dy,DRED)
    rect(d,13,21+dy,19,21+dy,OUT)
    rect(d,10,25+dy,22,26+dy,DRED)

    # ---- hood / head ----
    rect(d,8,2+dy,24,15+dy,OUT)
    rect(d,9,3+dy,23,14+dy,DRED)
    rect(d,11,4+dy,17,5+dy,RED)
    # face
    rect(d,11,6+dy,21,12+dy,SKIN)
    rect(d,11,12+dy,21,12+dy,SKIN_SH)
    # visor
    rect(d,10,7+dy,22,9+dy,OUT)
    rect(d,11,8+dy,21,8+dy,VIS)
    if blink:
        # blink
        rect(d,11,8+dy,21,8+dy,OUT)
    else:
        px(d,13,8+dy,CYAN); px(d,14,8+dy,CYAN); px(d,18,8+dy,CYAN); px(d,19,8+dy,CYAN)
    # mouth
    px(d,15,11+dy,OUT); px(d,16,11+dy,OUT); px(d,17,11+dy,OUT)
    # hood rim shading
    rect(d,10,6+dy,10,12+dy,DRED); rect(d,22,6+dy,22,12+dy,DRED)
    # strings
    px(d,14,14+dy,SHOE); px(d,14,15+dy,SHOE); px(d,18,14+dy,SHOE); px(d,18,15+dy,SHOE)

    # ---- arms / laptop ----
    if pose=='sit':
        # open laptop on lap (in front of torso)
        rect(d,10,18,22,28,OUT)
        rect(d,11,19,21,27,VIS)
        # code lines on screen
        rows=[(12,20,17,SCR),(14,20,19,SCR2),(12,22,15,SCR),(17,22,20,SCR),
              (12,24,19,SCR2),(12,26,16,SCR)]
        for x0,y,x1,c in rows: rect(d,x0,y,x1,y,c)
        # base
        rect(d,8,28,24,30,OUT); rect(d,9,29,23,29,LAP)
        # hands on sides of laptop (typing)
        ty=1 if frame%2 else 0
        rect(d,7,22+ty,9,25+ty,OUT); rect(d,8,23+ty,8,24+ty,SKIN)
        rect(d,23,22-ty,25,25-ty,OUT); rect(d,24,23-ty,24,24-ty,SKIN)
    elif pose=='jump':
        # arms raised out
        thick_line(d,(10,17+dy),(4,10+dy),5,3,OUT,RED)
        thick_line(d,(22,17+dy),(28,10+dy),5,3,OUT,RED)
        # hands
        rect(d,2,7+dy,6,11+dy,OUT); rect(d,3,8+dy,5,10+dy,SKIN)
        rect(d,26,7+dy,30,11+dy,OUT); rect(d,27,8+dy,29,10+dy,SKIN)
    elif pose=='cheer':
        # arms straight up
        thick_line(d,(11,16+dy),(6,7+dy),5,3,OUT,RED)
        thick_line(d,(21,16+dy),(26,7+dy),5,3,OUT,RED)
        rect(d,4,4+dy,8,8+dy,OUT); rect(d,5,5+dy,7,7+dy,SKIN)
        rect(d,24,4+dy,28,8+dy,OUT); rect(d,25,5+dy,27,7+dy,SKIN)
        # sparkles
        if frame%2==0:
            px(d,2,4+dy,GOLD); px(d,3,3+dy,GOLD); px(d,1,6+dy,GOLD)
            px(d,29,4+dy,GOLD); px(d,30,5+dy,GOLD); px(d,28,2+dy,GOLD)
        else:
            px(d,3,2+dy,GOLD); px(d,2,5+dy,GOLD); px(d,30,3+dy,GOLD); px(d,29,6+dy,GOLD)
    elif pose=='land':
        # arms out for balance
        thick_line(d,(10,19+dy),(5,23+dy),5,3,OUT,RED)
        thick_line(d,(22,19+dy),(27,23+dy),5,3,OUT,RED)
        rect(d,3,22+dy,7,25+dy,OUT); rect(d,4,23+dy,6,24+dy,SKIN)
        rect(d,25,22+dy,29,25+dy,OUT); rect(d,26,23+dy,28,24+dy,SKIN)
    else: # stand/idle: closed laptop under left arm + relaxed arms
        rect(d,2,19+dy,8,26+dy,OUT)
        rect(d,3,20+dy,7,25+dy,LAP)
        rect(d,3,20+dy,7,21+dy,RED)
        px(d,5,23+dy,GOLD)
        # left arm over laptop
        rect(d,5,17+dy,9,25+dy,OUT); rect(d,6,18+dy,8,24+dy,RED)
        rect(d,5,25+dy,9,28+dy,OUT); rect(d,6,26+dy,8,27+dy,SKIN)
        # right arm
        rect(d,23,17+dy,27,25+dy,OUT); rect(d,24,18+dy,26,24+dy,RED)
        rect(d,23,25+dy,27,28+dy,OUT); rect(d,24,26+dy,26,27+dy,SKIN)

    if flip:
        im=im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.resize((W*S,H*S), Image.NEAREST)

if __name__=='__main__':
    poses=[('stand',0),('sit',0),('sit',1),('jump',0),('cheer',0),('cheer',1),('land',0)]
    sheet=Image.new('RGBA',(len(poses)*W*S, H*S+40),(20,16,20,255))
    dd=ImageDraw.Draw(sheet)
    for i,(p,f) in enumerate(poses):
        sp=draw_sprite(p,f)
        sheet.alpha_composite(sp,(i*W*S,0))
        dd.text((i*W*S+10,H*S+10),f"{p} {f}",fill=(240,240,240,255))
    sheet.save('/tmp/sprite_sheet.png')
    print('saved')
