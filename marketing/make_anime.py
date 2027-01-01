from PIL import Image, ImageDraw, ImageFilter
import math, random

W=H=1400
im=Image.new('RGBA',(W,H),(0,0,0,0))
d=ImageDraw.Draw(im)

GOLD=(255,214,84,255)
GOLD_HI=(255,245,170,255)
GOLD_SH=(230,150,30,255)
ORANGE=(255,120,20,255)
RED=(220,34,44,255)
RED_HI=(255,92,92,255)
RED_SH=(130,14,24,255)
SKIN=(250,205,170,255)
SKIN_SH=(205,145,120,255)
OUT=(22,10,16,255)
DARK=(25,22,32,255)
CYAN=(120,245,255,255)
WHITE=(255,250,235,255)
VIS=(20,18,28,255)

def poly(pts, fill, outline=OUT, width=8):
    d.polygon(pts, fill=fill)
    if outline and width:
        d.line(pts+[pts[0]], fill=outline, width=width, joint='curve')

def ellipse(box, fill, outline=OUT, width=8):
    d.ellipse(box, fill=fill, outline=outline, width=width)

def line(pts, fill, width=12):
    d.line(pts, fill=fill, width=width, joint='curve')

# ---------- aura flames behind ----------
aura = Image.new('RGBA',(W,H),(0,0,0,0))
ad = ImageDraw.Draw(aura)
cx,cy=700,720
for i in range(22):
    a=math.radians(-90 + (i-10.5)*10.0)
    r0=430+ (i%3)*35
    r1=560+ (i%4)*35
    w=0.10
    p1=(cx+math.cos(a-w)*r0, cy+math.sin(a-w)*r0*0.95)
    p2=(cx+math.cos(a)*r1, cy+math.sin(a)*r1*0.95)
    p3=(cx+math.cos(a+w)*r0, cy+math.sin(a+w)*r0*0.95)
    ad.polygon([p1,p2,p3], fill=(255,160,20,95 if i%2 else 130))
# lower aura
for i in range(14):
    a=math.radians(20 + i*10)
    r0=380
    r1=520+(i%3)*30
    p1=(cx+math.cos(a-0.09)*r0, cy+math.sin(a-0.09)*r0*0.9)
    p2=(cx+math.cos(a)*r1, cy+math.sin(a)*r1*0.9)
    p3=(cx+math.cos(a+0.09)*r0, cy+math.sin(a+0.09)*r0*0.9)
    ad.polygon([p1,p2,p3], fill=(255,200,40,80))
aura=aura.filter(ImageFilter.GaussianBlur(8))
im.alpha_composite(aura)

# ---------- hair spikes (back layer) ----------
# big Super Saiyan spikes
spikes=[
    ([(560,470),(470,180),(650,360)], GOLD_SH),
    ([(620,430),(650,90),(760,360)], GOLD),
    ([(700,420),(830,70),(880,390)], GOLD),
    ([(780,450),(1040,180),(940,500)], GOLD_SH),
    ([(820,520),(1130,360),(900,600)], GOLD),
    ([(500,520),(300,400),(520,620)], GOLD),
    ([(470,590),(250,620),(520,690)], GOLD_SH),
    ([(900,600),(1160,640),(890,720)], GOLD),
    ([(580,430),(520,240),(690,380)], GOLD),
]
for pts,col in spikes:
    poly(pts,col,OUT,10)
# hair highlights
poly([(650,110),(690,330),(720,360)], GOLD_HI, None)
poly([(830,100),(860,330),(820,360)], GOLD_HI, None)
poly([(1000,210),(920,420),(900,430)], GOLD_HI, None)

# ---------- hood / back ----------
ellipse([470,520,930,940], RED_SH, OUT, 10)
# hood shadow
ellipse([520,560,880,900], (110,10,18,255), None)

# ---------- torso hoodie ----------
poly([(520,760),(610,700),(790,700),(880,760),(940,1120),(460,1120)], RED, OUT, 10)
# hoodie shading and folds
poly([(520,760),(610,700),(650,860),(540,940)], RED_SH, None)
poly([(790,700),(880,760),(860,940),(760,860)], RED_HI, None)
poly([(600,1010),(800,1010),(820,1120),(580,1120)], RED_SH, None)
# zipper / drawstrings
line([(700,760),(700,1080)], OUT, 8)
line([(660,760),(645,900)], GOLD, 7)
line([(740,760),(755,900)], GOLD, 7)

# ---------- arms (power-up bent) ----------
# left arm
poly([(520,760),(430,820),(350,700),(300,760),(420,980),(560,920)], RED, OUT, 10)
poly([(430,820),(390,870),(420,980),(520,900)], RED_SH, None)
# left fist
ellipse([250,650,360,770], SKIN, OUT, 10)
# right arm
poly([(880,760),(970,820),(1050,700),(1100,760),(980,980),(840,920)], RED, OUT, 10)
poly([(970,820),(1010,870),(980,980),(880,900)], RED_HI, None)
# right fist
ellipse([1040,650,1150,770], SKIN, OUT, 10)
# fist lines
line([(280,690),(330,690)], SKIN_SH, 6)
line([(1070,690),(1120,690)], SKIN_SH, 6)

# ---------- legs ----------
poly([(560,1110),(690,1110),(660,1320),(500,1320)], DARK, OUT, 10)
poly([(710,1110),(840,1110),(900,1320),(740,1320)], DARK, OUT, 10)
# shoes
poly([(470,1290),(670,1290),(690,1370),(450,1370)], RED, OUT, 10)
poly([(730,1290),(930,1290),(950,1370),(710,1370)], RED, OUT, 10)
line([(500,1345),(640,1345)], RED_HI, 8)
line([(760,1345),(900,1345)], RED_HI, 8)

# ---------- head ----------
ellipse([555,380,845,700], SKIN, OUT, 12)
# ears
ellipse([530,500,580,590], SKIN, OUT, 8)
ellipse([820,500,870,590], SKIN, OUT, 8)
# face shading
poly([(760,420),(845,500),(820,650),(760,620)], SKIN_SH, None)
# visor band
poly([(565,470),(835,470),(820,570),(580,570)], VIS, OUT, 10)
# eyes glowing anime
ellipse([610,495,680,555], CYAN, None)
ellipse([730,495,800,555], CYAN, None)
ellipse([630,510,665,545], WHITE, None)
ellipse([750,510,785,545], WHITE, None)
# eyebrows angry
line([(590,465),(680,485)], OUT, 12)
line([(815,465),(720,485)], OUT, 12)
# mouth smirk
line([(650,625),(700,640),(750,625)], OUT, 8)
# visor glint
line([(590,485),(660,485)], (180,250,255,180), 5)

# ---------- laptop floating ----------
# open laptop at right lower
poly([(980,930),(1220,930),(1260,1030),(940,1030)], DARK, OUT, 10)
poly([(980,930),(1010,800),(1250,800),(1220,930)], DARK, OUT, 10)
poly([(1010,812),(1238,812),(1212,918),(990,918)], (16,12,20,255), OUT, 4)
# glowing code lines on screen
for i in range(5):
    y=832+i*15
    line([(1025,y),(1120+ (i%3)*40,y)], CYAN if i%2 else RED_HI, 5)
# keyboard glow
line([(970,1000),(1230,1000)], CYAN, 5)

# ---------- lightning bolts ----------
def bolt(points, col=GOLD_HI, w=7):
    line(points, col, w)
    line(points, (255,255,220,220), max(2,w//3))
bolt([(300,260),(360,340),(320,360),(410,460)], GOLD_HI, 9)
bolt([(1090,300),(1020,380),(1070,400),(990,500)], GOLD_HI, 9)
bolt([(260,760),(330,800),(300,850),(380,910)], CYAN, 7)
bolt([(1130,820),(1070,860),(1100,910),(1030,960)], CYAN, 7)
# sparkles
for x,y,r in [(350,500,8),(1060,520,7),(420,1080,6),(1010,1150,6),(700,100,5)]:
    d.ellipse([x-r,y-r,x+r,y+r], fill=(255,255,220,230))

# subtle outline/glow around character
from pathlib import Path
Path(__file__).resolve().parent.joinpath('bloodshot/assets/slop_anime.png').parent.mkdir(parents=True, exist_ok=True)
im.save(Path(__file__).resolve().parent.joinpath('bloodshot/assets/slop_anime.png'))
print('wrote', im.size)
