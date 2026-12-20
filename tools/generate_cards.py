#!/usr/bin/env python3
"""Facce carta uniche: ogni carta ha illustrazione propria, nessuna condivisa."""
import math, os, re, random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
EL = {"Sangue":(217,38,51),"Luce":(255,217,51),"Meccanico":(140,140,153),
      "Mente":(64,115,242),"Botanico":(51,191,77),"Generico":(153,153,153)}
SYM = {"Sangue":"S","Luce":"L","Meccanico":"M","Mente":"Me","Botanico":"B","Generico":"G"}
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

def slug(n):
    out="".join(c if c.isalnum() else "_" for c in n.lower())
    return re.sub("_+","_",out).strip("_")

def parse_cards():
    src=open(os.path.join(ROOT,"scripts/main.gd")).read()
    cards=[]
    for m in re.finditer(r'C\("([^"]+)","([^"]+)",\{([^}]*)\},"([^"]*)"(?:,(\d+),(\d+))?', src):
        name,kind,cost_s,text,atk,hp=m.groups()
        cost={}
        for k,v in re.findall(r'"(\w+)":(\d+)',cost_s): cost[k]=int(v)
        # production for terrains: look ahead in same line
        line=src[m.start():src.find("\n",m.start())]
        prod={}
        pm=re.search(r'\{((?:"\w+":\d+,?)+)\},\d+\)',line)
        if kind=="Terreno" and pm:
            for k,v in re.findall(r'"(\w+)":(\d+)',pm.group(1)): prod[k]=int(v)
        cards.append(dict(name=name,kind=kind,cost=cost,text=text,
                          atk=int(atk or 0),hp=int(hp or 0),prod=prod))
    return cards

def identity(c):
    ids=[k for k in c["cost"] if k!="Generico"]
    for k in c["prod"]:
        if k not in ids: ids.append(k)
    return ids or ["Generico"]

# ---------- drawing helpers (illustration window 36,120 .. 476,430) ----------
W,H=512,720
def sky(d,top,bottom):
    for y in range(120,430):
        t=(y-120)/310
        col=tuple(int(top[i]+(bottom[i]-top[i])*t) for i in range(3))
        d.line([(36,y),(476,y)],fill=col)
def sun(d,x=400,y=175,r=34,col=(255,224,120)):
    for rr,a in [(r+26,(255,240,190)),(r+12,(255,232,150))]:
        d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=a)
    d.ellipse([x-r,y-r,x+r,y+r],fill=col,outline=(230,180,60),width=3)
def hills(d,col=(92,168,84),col2=(70,140,66),y=330):
    d.ellipse([-120,y,300,y+220],fill=col2)
    d.ellipse([200,y-30,620,y+210],fill=col)
    d.rectangle([36,400,476,430],fill=col2)
def tree(d,x,y,s=1.0,leaf=(52,140,66),trunk=(110,76,44)):
    d.rectangle([x-7*s,y-70*s,x+7*s,y],fill=trunk)
    for dx,dy,r in [(0,-110,52),(-42,-82,38),(42,-82,38),(0,-70,44)]:
        d.ellipse([x+(dx-r)*s,y+(dy-r)*s,x+(dx+r)*s,y+(dy+r)*s],fill=leaf)
def pine(d,x,y,s=1.0,col=(38,110,64)):
    d.rectangle([x-6*s,y-40*s,x+6*s,y],fill=(100,70,42))
    for i,(w,yy) in enumerate([(64,0),(50,-52),(36,-100)]):
        d.polygon([(x-w*s,y+yy*s),(x+w*s,y+yy*s),(x,y+(yy-78)*s)],fill=col)
def flower(d,x,y,c,r=9):
    for a in range(6):
        px,py=x+math.cos(a*math.pi/3)*r,y+math.sin(a*math.pi/3)*r
        d.ellipse([px-r*0.75,py-r*0.75,px+r*0.75,py+r*0.75],fill=c)
    d.ellipse([x-5,y-5,x+5,y+5],fill=(255,214,64))
def flowers(d,rng,n=16,y0=360):
    cols=[(244,114,182),(251,191,36),(255,255,255),(167,139,250),(248,113,113)]
    for i in range(n):
        x=rng.uniform(55,460); y=rng.uniform(y0,420)
        d.line([(x,y),(x,y+16)],fill=(52,140,66),width=3)
        flower(d,x,y,cols[i%5],rng.uniform(6,11))
def house(d,x,y,w=150,h=110,wall=(238,220,190),roof=(178,84,58)):
    d.rectangle([x-w/2,y-h,x+w/2,y],fill=wall,outline=(90,64,40),width=3)
    d.polygon([(x-w/2-16,y-h),(x+w/2+16,y-h),(x,y-h-64)],fill=roof,outline=(90,50,36))
    d.rectangle([x-18,y-62,x+18,y],fill=(110,72,40))
    for dx in (-w/2+24,w/2-44):
        d.rectangle([x+dx,y-h+26,x+dx+22,y-h+52],fill=(255,214,110),outline=(90,64,40),width=2)
def tower(d,x,y,w=86,h=190,wall=(226,214,192),roof=(150,70,60)):
    d.rectangle([x-w/2,y-h,x+w/2,y],fill=wall,outline=(90,80,60),width=3)
    for i in range(4):
        d.rectangle([x-w/2+i*w/4,y-h-22,x-w/2+(i+0.6)*w/4,y-h],fill=wall,outline=(90,80,60),width=2)
    d.polygon([(x-w/2-10,y-h-20),(x+w/2+10,y-h-20),(x,y-h-96)],fill=roof)
    d.rectangle([x-14,y-58,x+14,y],fill=(110,72,40))
    d.ellipse([x-13,y-h+30,x+13,y-h+62],fill=(255,214,110),outline=(90,80,60),width=2)
def gear(d,x,y,r,col=(190,160,90)):
    for i in range(8):
        a=i*math.pi/4
        px,py=x+math.cos(a)*r,y+math.sin(a)*r
        d.ellipse([px-r*0.28,py-r*0.28,px+r*0.28,py+r*0.28],fill=col)
    d.ellipse([x-r,y-r,x+r,y+r],fill=col,outline=(110,92,50),width=3)
    d.ellipse([x-r*0.38,y-r*0.38,x+r*0.38,y+r*0.38],fill=(240,235,220),outline=(110,92,50),width=3)
def robot(d,x,y,s=1.0,body=(168,178,192),accent=(80,200,230),broken=False,hat=False):
    d.rounded_rectangle([x-52*s,y-120*s,x+52*s,y-10*s],18*s,fill=body,outline=(70,78,92),width=3)
    d.rounded_rectangle([x-42*s,y-196*s,x+42*s,y-128*s],16*s,fill=body,outline=(70,78,92),width=3)
    for dx in (-20,20):
        d.ellipse([x+(dx-10)*s,y-176*s,x+(dx+10)*s,y-156*s],fill=accent)
    d.line([(x-22*s,y-142*s),(x+22*s,y-142*s)],fill=(70,78,92),width=int(4*s))
    gear(d,x,y-66*s,26*s,(210,180,100))
    for sx in (-1,1):
        d.line([(x+sx*52*s,y-105*s),(x+sx*86*s,y-40*s)],fill=body,width=int(17*s))
        d.ellipse([x+(sx*86-13)*s,y-54*s,x+(sx*86+13)*s,y-28*s],fill=body,outline=(70,78,92),width=2)
        d.line([(x+sx*26*s,y-10*s),(x+sx*30*s,y+34*s)],fill=body,width=int(19*s))
    d.line([(x,y-196*s),(x+(18 if broken else 0)*s,y-238*s)],fill=(70,78,92),width=int(5*s))
    d.ellipse([x+(10 if broken else -9)*s,y-252*s,x+(28 if broken else 9)*s,y-234*s],fill=(255,90,90) if broken else accent)
    if hat:
        d.polygon([(x-58*s,y-196*s),(x+58*s,y-196*s),(x,y-262*s)],fill=(240,190,60))
def humanoid(d,x,y,s=1.0,cloth=(90,160,90),skin=(245,205,165),hat=(240,200,80),zombie=False):
    if zombie: skin=(150,205,140); cloth=(90,110,80)
    d.rounded_rectangle([x-44*s,y-118*s,x+44*s,y],20*s,fill=cloth,outline=(60,60,50),width=3)
    d.ellipse([x-38*s,y-196*s,x+38*s,y-120*s],fill=skin,outline=(120,90,60),width=3)
    for dx in (-15,15):
        d.ellipse([x+(dx-6)*s,y-168*s,x+(dx+6)*s,y-156*s],fill=(200,40,40) if zombie else (40,36,32))
    d.arc([x-18*s,y-158*s,x+18*s,y-132*s],15,165,fill=(120,70,50),width=int(4*s))
    d.ellipse([x-62*s,y-216*s,x+62*s,y-188*s],fill=hat,outline=(150,120,50),width=2)
    d.polygon([(x-40*s,y-204*s),(x+40*s,y-204*s),(x,y-258*s)],fill=hat,outline=(150,120,50))
    for sx in (-1,1):
        d.line([(x+sx*44*s,y-100*s),(x+sx*78*s,y-34*s)],fill=cloth,width=int(16*s))
def veg_man(d,x,y,s=1.0,body=(110,190,90),dark=(70,150,66),crown=(244,160,190)):
    d.ellipse([x-58*s,y-150*s,x+58*s,y-10*s],fill=body,outline=dark,width=3)
    for i in range(9):
        a=i*math.pi*2/9
        px,py=x+math.cos(a)*44*s,y-168*s+math.sin(a)*16*s
        d.ellipse([px-20*s,py-13*s,px+20*s,py+13*s],fill=dark)
    for i in range(7):
        a=i*math.pi*2/7
        px,py=x+math.cos(a)*30*s,y-196*s+math.sin(a)*12*s
        d.ellipse([px-16*s,py-11*s,px+16*s,py+11*s],fill=crown)
    d.ellipse([x-14*s,y-210*s,x+14*s,y-184*s],fill=(255,214,64))
    for dx in (-20,20):
        d.ellipse([x+(dx-7)*s,y-112*s,x+(dx+7)*s,y-98*s],fill=(36,50,36))
    d.arc([x-20*s,y-104*s,x+20*s,y-74*s],15,165,fill=(50,90,50),width=int(4*s))
    for sx in (-1,1):
        d.line([(x+sx*54*s,y-90*s),(x+sx*92*s,y-130*s)],fill=dark,width=int(13*s))
        d.line([(x+sx*24*s,y-12*s),(x+sx*34*s,y+30*s)],fill=dark,width=int(13*s))

def motif(d,name,rng):
    n=name.lower()
    # default fairytale backdrop varies by hash
    palettes=[((150,205,250),(235,248,255)),((255,205,170),(255,244,220)),
              ((190,225,190),(245,255,235)),((205,195,245),(245,240,255)),
              ((250,200,205),(255,240,238)),((170,220,235),(240,252,255))]
    top,bot=palettes[sum(name.encode())%len(palettes)]
    sky(d,top,bot); sun(d,398,172,32)
    for cx,cy in [(110,165),(250,150)]:
        for dx,dy,r in [(0,0,34),(-34,8,25),(34,8,25)]:
            d.ellipse([cx+dx-r,cy+dy-r*0.6,cx+dx+r,cy+dy+r*0.6],fill=(255,255,255))
    hills(d)
    cx,gy=256,398
    if "maiale" in n and "parassita" not in n:
        d.ellipse([cx-105,gy-128,cx+105,gy-18],fill=(248,178,195),outline=(200,120,140),width=4)
        d.ellipse([cx+62,gy-142,cx+138,gy-58],fill=(250,190,205),outline=(200,120,140),width=4)
        d.ellipse([cx+112,gy-112,cx+146,gy-76],fill=(244,150,175))
        for dx in (122,134): d.ellipse([cx+dx-4,gy-100,cx+dx+4,gy-88],fill=(170,90,110))
        d.ellipse([cx+84,gy-126,cx+96,gy-114],fill=(50,40,44))
        d.polygon([(cx+70,gy-138),(cx+92,gy-168),(cx+104,gy-134)],fill=(244,150,175))
        for dx in (-72,-30,42,78): d.rectangle([cx+dx,gy-30,cx+dx+17,gy+4],fill=(240,160,180))
        d.arc([cx-140,gy-128,cx-102,gy-88],80,340,fill=(220,130,155),width=6)
        flowers(d,rng,20)
    elif "parassita" in n:
        d.ellipse([cx-95,gy-110,cx+95,gy-20],fill=(248,178,195),outline=(200,120,140),width=4)
        d.ellipse([cx+55,gy-126,cx+125,gy-52],fill=(250,190,205))
        for i in range(5):
            x=cx-70+i*34
            d.arc([x,gy-150-i*8,x+52,gy-92-i*8],200,520,fill=(140,200,90),width=9)
            d.ellipse([x+42,gy-128-i*8,x+62,gy-108-i*8],fill=(90,170,70))
        flower(d,cx-120,gy-160,(190,240,140),14); flower(d,cx+130,gy-170,(190,240,140),12)
    elif "agricoltore" in n:
        tree(d,105,gy,0.9); humanoid(d,cx,gy,1.0)
        d.line([(cx+78,gy-34),(cx+128,gy+6)],fill=(120,84,44),width=8)
        d.line([(cx+104,gy-16),(cx+142,gy-30)],fill=(150,155,165),width=9)
        for i in range(6): flower(d,90+i*62,gy-8,(251,191,36),10)
    elif "zombie" in n:
        pine(d,95,gy,1.0,(60,110,80)); pine(d,420,gy,0.85,(60,110,80))
        humanoid(d,cx,gy,1.05,zombie=True,hat=(120,60,60))
        d.rectangle([cx-88,gy-96,cx-38,gy-34],fill=(150,60,60),outline=(90,40,40),width=3)
        d.line([(cx-63,gy-96),(cx-63,gy-34)],fill=(240,230,200),width=4)
        for i in range(4): flower(d,140+i*70,gy-6,(220,90,110),10)
    elif "piccolo uomo" in n:
        tree(d,410,gy,0.8); veg_man(d,cx,gy-26,0.78)
        flower(d,cx-120,gy-30,(244,114,182),16); flower(d,cx+122,gy-22,(251,191,36),14)
    elif "grande uomo" in n:
        veg_man(d,cx,gy+8,1.28,body=(90,175,80),crown=(251,191,36))
        tree(d,88,gy,0.62); tree(d,428,gy,0.62)
    elif "cavalier" in n:
        veg_man(d,cx-30,gy,1.02,crown=(220,225,235))
        d.polygon([(cx+62,gy-168),(cx+138,gy-140),(cx+128,gy-34),(cx+62,gy-6)],fill=(190,200,215),outline=(100,110,130),width=4)
        flower(d,cx+98,gy-96,(80,170,90),17)
        d.line([(cx-118,gy-190),(cx-70,gy-70)],fill=(210,218,230),width=11)
        d.line([(cx-132,gy-172),(cx-100,gy-198)],fill=(190,160,90),width=8)
    elif "bombospino" in n:
        d.ellipse([cx-92,gy-196,cx+92,gy-12],fill=(105,180,85),outline=(66,140,62),width=4)
        for i in range(26):
            a=i*math.pi*2/26; x1,y1=cx+math.cos(a)*84,gy-104+math.sin(a)*84
            x2,y2=cx+math.cos(a)*128,gy-104+math.sin(a)*128
            d.line([(x1,y1),(x2,y2)],fill=(150,116,64),width=7)
        for dx in (-30,30): d.ellipse([cx+dx-8,gy-122,cx+dx+8,gy-106],fill=(36,50,36))
        d.arc([cx-26,gy-112,cx+26,gy-76],15,165,fill=(50,90,50),width=5)
        for i in range(7): flower(d,105+i*52,gy-4,(251,191,36),9)
    elif "florucertola" in n:
        d.ellipse([cx-115,gy-105,cx+75,gy-25],fill=(105,195,110),outline=(66,150,76),width=4)
        d.ellipse([cx+48,gy-140,cx+142,gy-62],fill=(120,205,120),outline=(66,150,76),width=4)
        d.ellipse([cx+102,gy-122,cx+116,gy-108],fill=(36,50,36))
        for i in range(6):
            x=cx-92+i*32
            d.polygon([(x,gy-98),(x+16,gy-142),(x+32,gy-98)],fill=(244,160,190))
        d.arc([cx-205,gy-95,cx-105,gy-8],90,300,fill=(90,175,96),width=15)
        for dx in (-70,30): d.line([(cx+dx,gy-30),(cx+dx-8,gy+4)],fill=(80,165,86),width=15)
        flowers(d,rng,14)
    elif "negania" in n:
        for i in range(5):
            x=cx-88+i*36; y=gy-58-math.sin(i*1.25)*44
            d.ellipse([x-42,y-42,x+42,y+42],fill=(96,190,120),outline=(60,150,84),width=3)
        d.ellipse([cx+62,gy-238,cx+152,gy-152],fill=(110,205,130),outline=(60,150,84),width=4)
        d.ellipse([cx+112,gy-214,cx+126,gy-200],fill=(36,50,36))
        for i in range(8):
            a=i*math.pi/4; flower(d,cx+107+math.cos(a)*52,gy-238+math.sin(a)*22,(244,150,205),11)
        flowers(d,rng,18)
    elif "draghetto" in n:
        d.ellipse([cx-78,gy-150,cx+78,gy-16],fill=(120,205,130),outline=(70,160,90),width=4)
        d.ellipse([cx-52,gy-238,cx+52,gy-140],fill=(135,218,145),outline=(70,160,90),width=4)
        for sx in (-1,1):
            d.polygon([(cx+sx*58,gy-150),(cx+sx*168,gy-238),(cx+sx*142,gy-92)],fill=(250,190,210),outline=(210,130,160),width=3)
            d.polygon([(cx+sx*34,gy-232),(cx+sx*52,gy-282),(cx+sx*62,gy-226)],fill=(250,240,210))
        for dx in (-20,20): d.ellipse([cx+dx-7,gy-202,cx+dx+7,gy-188],fill=(36,50,36))
        d.ellipse([cx-24,gy-172,cx+24,gy-146],fill=(250,230,200))
        tree(d,92,gy,0.85); 
        for i in range(6): d.ellipse([70+i*8,gy-190+(i%3)*26,86+i*8,gy-174+(i%3)*26],fill=(240,90,90))
    elif "vagabondo" in n:
        robot(d,cx,gy-30,1.0,body=(150,165,185),accent=(255,205,90),hat=True)
        d.rectangle([cx-118,gy-150,cx-72,gy-58],fill=(190,90,70),outline=(120,60,44),width=3)
        d.line([(cx+86,gy-64),(cx+132,gy+2)],fill=(120,84,44),width=8)
    elif "imperfect" in n:
        robot(d,cx,gy-30,0.92,body=(175,180,190),accent=(255,120,110),broken=True)
        gear(d,cx+128,gy-42,34); gear(d,cx-130,gy-24,24,(170,175,185))
    elif "ingegnere" in n:
        humanoid(d,cx,gy,1.0,cloth=(90,130,175),hat=(250,205,70))
        gear(d,cx+112,gy-66,36)
        d.line([(cx-80,gy-40),(cx-128,gy-96)],fill=(160,165,175),width=12)
        d.ellipse([cx-146,gy-118,cx-112,gy-84],outline=(160,165,175),width=10)
    elif "granaio" in n:
        house(d,cx,gy,210,150,wall=(196,120,80),roof=(150,70,50))
        for dx in (-150,128):
            d.ellipse([cx+dx,gy-58,cx+dx+62,gy+2],fill=(240,205,105),outline=(190,155,70),width=3)
        d.line([(cx,gy-238),(cx,gy-292)],fill=(110,76,44),width=5)
        d.polygon([(cx,gy-292),(cx+62,gy-276),(cx,gy-258)],fill=(250,205,80))
        flowers(d,rng,12)
    elif "casa fungo" in n:
        d.rectangle([cx-78,gy-128,cx+78,gy],fill=(242,230,205),outline=(150,120,84),width=3)
        d.pieslice([cx-150,gy-258,cx+150,gy-88],180,360,fill=(214,84,74),outline=(150,52,46),width=4)
        for x,y,r in [(-82,-196,17),(-18,-226,22),(58,-202,15),(104,-168,12),(-122,-162,12)]:
            d.ellipse([cx+x-r,gy+y-r,cx+x+r,gy+y+r],fill=(255,246,228))
        d.rectangle([cx-20,gy-84,cx+20,gy],fill=(130,84,48))
        for dx in (-118,96):
            d.rectangle([cx+dx,gy-44,cx+dx+22,gy],fill=(242,230,205))
            d.pieslice([cx+dx-24,gy-104,cx+dx+46,gy-34],180,360,fill=(232,120,90))
    elif "caverna" in n:
        for i,(x,y,r) in enumerate([(110,300,95),(200,255,115),(315,248,125),(415,300,95)]):
            d.ellipse([x-r,y-r,x+r,y+r],fill=(140,138,132) if i%2 else (122,120,116))
        d.ellipse([cx-72,gy-190,cx+72,gy+4],fill=(28,28,38))
        d.ellipse([cx-52,gy-168,cx+52,gy-4],fill=(48,48,66))
        for x,y in [(150,360),(368,352),(402,392)]:
            d.polygon([(x,y),(x+18,y-58),(x+36,y)],fill=(150,220,250),outline=(90,170,220),width=2)
    elif "sede del seme" in n:
        d.pieslice([cx-140,gy-300,cx+140,gy-20],180,360,fill=(190,235,215),outline=(90,160,130),width=5)
        for a in range(-70,71,35):
            x=cx+math.sin(math.radians(a))*132
            d.line([(x,gy-52),(cx+math.sin(math.radians(a))*36,gy-252)],fill=(90,160,130),width=4)
        d.ellipse([cx-38,gy-132,cx+38,gy-36],fill=(150,105,60),outline=(105,72,38),width=4)
        d.arc([cx-38,gy-132,cx+38,gy-36],90,270,fill=(240,225,190),width=7)
        d.line([(cx,gy-132),(cx,gy-196)],fill=(80,170,90),width=8)
        flower(d,cx,gy-212,(244,150,205),20)
        d.rectangle([cx-150,gy-34,cx+150,gy],fill=(214,198,168),outline=(150,128,92),width=3)
    elif "falciatore" in n:
        tower(d,cx-62,gy,104,190,wall=(198,205,215),roof=(90,100,118))
        d.line([(cx+36,gy-30),(cx+128,gy-238)],fill=(120,84,44),width=10)
        d.arc([cx+38,gy-300,cx+208,gy-150],300,95,fill=(215,224,235),width=15)
        gear(d,cx-62,gy-118,30)
    elif "castello" in n:
        tower(d,cx,gy,128,235,wall=(250,205,170),roof=(235,130,60))
        for sx in (-1,1): tower(d,cx+sx*112,gy,76,160,wall=(250,215,185),roof=(235,130,60))
        for i in range(5): flower(d,105+i*76,gy-8,(250,150,90),11)
        d.ellipse([cx-16,gy-150,cx+16,gy-118],fill=(120,90,70))
    elif "fonderia" in n:
        house(d,cx-40,gy,220,140,wall=(180,188,200),roof=(100,108,124))
        d.rectangle([cx+92,gy-262,cx+132,gy-120],fill=(140,148,162),outline=(90,96,110),width=3)
        for i in range(4):
            d.ellipse([cx+82+i*16,gy-300-i*24,cx+142+i*16,gy-252-i*24],fill=(245,245,248))
        d.ellipse([cx-66,gy-92,cx-6,gy-28],fill=(255,140,60))
        gear(d,cx+128,gy-52,38)
    elif "raffinamento" in n:
        d.rectangle([cx-130,gy-150,cx+130,gy],fill=(190,200,214),outline=(100,110,128),width=4)
        for i in range(3):
            x=cx-82+i*82
            d.ellipse([x-30,gy-218,x+30,gy-140],fill=(170,225,240),outline=(100,160,190),width=4)
            d.ellipse([x-20,gy-176,x+20,gy-146],fill=(120,220,160))
        gear(d,cx,gy-66,42); gear(d,cx-112,gy-44,27,(170,175,185)); gear(d,cx+112,gy-44,27,(170,175,185))
    elif "praterie" in n:
        tree(d,110,gy,1.05); tree(d,405,gy,0.9); flowers(d,rng,30,335)
        d.ellipse([cx-80,gy-26,cx+80,gy+16],fill=(140,205,240))
    elif "campo agricolo" in n:
        for i in range(7):
            x=78+i*58
            d.polygon([(x,430),(x+30,430),(cx+(i-3)*22,318)],fill=(215,180,95) if i%2 else (170,135,80))
            for j in range(4):
                y=352+j*20; flower(d,x+15+(cx+(i-3)*22-x-15)*(430-y)/112,y,(250,215,110),7)
        humanoid(d,408,gy-40,0.62,cloth=(200,120,80))
    elif "campi giurati" in n:
        for i in range(5):
            x=92+i*82
            d.line([(x,gy),(x,gy-150)],fill=(120,84,44),width=6)
            d.polygon([(x,gy-150),(x+54,gy-132),(x,gy-112)],fill=[(90,180,100),(250,205,80),(240,130,150)][i%3])
        flowers(d,rng,22,350)
    elif "serra" in n:
        d.pieslice([cx-165,gy-320,cx+165,gy+10],180,360,fill=(195,238,222),outline=(90,165,135),width=5)
        for a in range(-75,76,25):
            d.line([(cx+math.sin(math.radians(a))*158,gy-30),(cx+math.sin(math.radians(a))*40,gy-272)],fill=(90,165,135),width=4)
        tree(d,cx-58,gy-16,0.78); veg_man(d,cx+76,gy-18,0.62)
        flowers(d,rng,14,368)
    elif "mercato" in n:
        for i,xx in enumerate([118,256,394]):
            d.rectangle([xx-58,gy-92,xx+58,gy],fill=(238,220,190),outline=(140,105,66),width=3)
            for j in range(6):
                d.polygon([(xx-66+j*22,gy-92),(xx-44+j*22,gy-92),(xx-55+j*22,gy-140)],
                          fill=(230,90,90) if j%2 else (255,246,228))
            for j in range(5): d.ellipse([xx-44+j*20,gy-66,xx-26+j*20,gy-48],fill=[(240,90,90),(250,180,70),(120,200,110)][(i+j)%3])
    elif "giardini" in n:
        for i,(y,w) in enumerate([(398,400),(356,330),(316,260)]):
            d.rounded_rectangle([cx-w/2,y-34,cx+w/2,y+8],16,fill=(105,185,100),outline=(70,145,72),width=3)
            for j in range(7): flower(d,cx-w/2+36+j*(w-72)/6,y-16,[(244,114,182),(251,191,36),(255,255,255)][(i+j)%3],10)
        tower(d,cx,330,70,120,wall=(245,238,220),roof=(190,160,90))
    elif "promontorio" in n:
        d.polygon([(36,430),(190,250),(330,300),(476,430)],fill=(150,175,130))
        d.polygon([(190,250),(330,300),(300,430),(170,430)],fill=(128,158,112))
        tree(d,225,292,0.85); flowers(d,rng,16,360)
        for i in range(5): flower(d,190+i*34,268-i*4,(190,240,255),10)
    elif "purghe" in n:
        hills(d,(150,120,105),(120,95,84),330)
        for i in range(17):
            x=70+i*23; h=90+((i*37)%70)
            d.line([(x,gy),(x+((i%5)-2)*16,gy-h)],fill=(70,52,48),width=7)
            d.ellipse([x+((i%5)-2)*16-5,gy-h-8,x+((i%5)-2)*16+5,gy-h+4],fill=(240,230,215))
        d.ellipse([cx-52,gy-92,cx+52,gy-22],fill=(105,82,76))
        d.ellipse([cx+34,gy-104,cx+82,gy-56],fill=(120,96,88))
    elif "luria" in n:
        for i,(x,h) in enumerate([(105,150),(185,205),(275,170),(360,225),(432,145)]):
            tower(d,x,gy,72,h,wall=(250,240,214),roof=(235,190,90))
        flowers(d,rng,12,378)
    elif "rovine" in n:
        for i,(x,h) in enumerate([(105,120),(195,185),(300,140),(405,205)]):
            d.rectangle([x-38,gy-h,x+38,gy],fill=(205,198,182),outline=(130,122,105),width=3)
            d.polygon([(x-38,gy-h),(x+38,gy-h-26),(x+38,gy-h)],fill=(180,172,155))
            d.ellipse([x-14,gy-h+34,x+14,gy-h+72],fill=(90,84,74))
        for i in range(8):
            x=80+i*50; d.line([(x,gy),(x+22,gy-70-(i%3)*26)],fill=(90,150,84),width=6)
    elif "foresta" in n:
        for x,s in [(88,1.1),(165,0.9),(350,1.0),(432,0.85)]: pine(d,x,gy,s)
        d.ellipse([cx-46,gy-150,cx+46,gy-52],fill=(225,242,255),outline=(160,200,235),width=3)
        for dx in (-16,16): d.ellipse([cx+dx-6,gy-118,cx+dx+6,gy-106],fill=(70,90,120))
        d.polygon([(cx-46,gy-70),(cx-20,gy-70),(cx-34,gy-18)],fill=(225,242,255))
        d.polygon([(cx+20,gy-70),(cx+46,gy-70),(cx+34,gy-18)],fill=(225,242,255))
        flowers(d,rng,12,372)
    elif "monti" in n:
        for x,h,c in [(120,190,(165,175,205)),(256,250,(185,195,225)),(395,180,(155,168,198))]:
            d.polygon([(x-105,gy),(x,gy-h),(x+105,gy)],fill=c)
            d.polygon([(x-34,gy-h+62),(x,gy-h),(x+34,gy-h+62),(x+12,gy-h+46),(x-8,gy-h+66)],fill=(255,255,255))
        tower(d,cx,gy-8,64,110,wall=(250,244,224),roof=(240,205,110))
    elif "yorkweather" in n:
        for i,(x,h) in enumerate([(100,165),(180,225),(268,185),(355,245),(435,160)]):
            d.rectangle([x-36,gy-h,x+36,gy],fill=(205,212,224),outline=(110,120,140),width=3)
            for wy in range(gy-h+24,gy-24,34):
                for wx in (-18,8): d.rectangle([x+wx,wy,x+wx+14,wy+18],fill=(255,220,130))
        gear(d,430,gy-34,30)
    elif "centrale" in n:
        d.rectangle([cx-150,gy-128,cx+90,gy],fill=(190,200,214),outline=(100,110,128),width=4)
        for i,x in enumerate([cx+112,cx+152]):
            d.rectangle([x-17,gy-252+i*34,x+17,gy-90],fill=(150,160,178),outline=(100,110,128),width=3)
            d.ellipse([x-34,gy-292+i*34,x+34,gy-246+i*34],fill=(245,245,248))
        gear(d,cx-70,gy-64,44); gear(d,cx+18,gy-50,32,(170,175,185))
        d.polygon([(cx-8,gy-238),(cx+34,gy-238),(cx+8,gy-176),(cx+42,gy-176),(cx-22,gy-104),(cx-2,gy-168),(cx-34,gy-168)],fill=(255,220,70))
    elif "big eb" in n:
        d.rectangle([cx-165,gy-170,cx+165,gy],fill=(175,185,202),outline=(95,105,125),width=4)
        d.rectangle([cx-165,gy-206,cx+165,gy-170],fill=(120,132,155))
        for i in range(4):
            x=cx-118+i*78; gear(d,x,gy-84,34)
        for i,x in enumerate([cx-128,cx+128]):
            d.rectangle([x-16,gy-292,x+16,gy-200],fill=(140,150,168))
            d.ellipse([x-36,gy-330,x+36,gy-284],fill=(245,245,248))
        d.text((cx-58,gy-196),"EB 7600",font=ImageFont.truetype(SERIF,30),fill=(255,240,200))
    elif "aggrovigliare" in n:
        tree(d,105,gy,0.9); tree(d,410,gy,0.9)
        for i in range(7):
            y=gy-170+i*22
            d.arc([cx-125,y-46,cx+125,y+46],i*28,i*28+265,fill=(80,175,92),width=11)
        for i in range(9): flower(d,130+i*32,gy-52-(i%3)*34,(244,160,205),10)
    elif "florealizzazione" in n:
        d.ellipse([cx-72,gy-190,cx+72,gy-46],fill=(205,205,212),outline=(140,140,155),width=4)
        for i in range(8):
            a=i*math.pi/4; flower(d,cx+math.cos(a)*86,gy-118+math.sin(a)*76,(244,150,205),15)
        d.line([(cx,gy-46),(cx,gy+2)],fill=(90,160,90),width=10)
        flowers(d,rng,12,378)
    elif "ripristino" in n:
        for r,c in [(118,(150,205,250)),(92,(170,225,170)),(66,(255,230,160)),(42,(255,255,255))]:
            d.ellipse([cx-r,gy-118-r*0.72,cx+r,gy-118+r*0.72],outline=c,width=11)
        tree(d,cx,gy-66,0.72); flowers(d,rng,14,366)
    elif "carnificazione" in n:
        d.ellipse([cx-118,gy-168,cx+118,gy-18],fill=(238,150,155),outline=(190,95,105),width=4)
        for i in range(9):
            x=cx-84+(i%5)*42; y=gy-132+(i//5)*58
            d.ellipse([x-24,y-20,x+24,y+20],fill=(250,185,190))
        for dx in (-44,44): d.ellipse([cx+dx-8,gy-116,cx+dx+8,gy-100],fill=(120,50,60))
        d.arc([cx-34,gy-96,cx+34,gy-52],15,165,fill=(150,70,80),width=6)
    elif "lilla" in n:
        tree(d,cx,gy,1.12,leaf=(150,120,210))
        for i in range(26):
            x=cx+rng.uniform(-95,95); y=gy-235+rng.uniform(0,105)
            flower(d,x,y,(196,160,245),rng.uniform(8,14))
        flowers(d,rng,10,380)
    elif "cubo convertitore" in n:
        d.polygon([(cx-82,gy-66),(cx,gy-118),(cx+82,gy-66),(cx,gy-14)],fill=(120,225,150),outline=(70,170,100),width=4)
        d.polygon([(cx-82,gy-66),(cx,gy-14),(cx,gy+52),(cx-82,gy)],fill=(86,200,120),outline=(70,170,100),width=4)
        d.polygon([(cx+82,gy-66),(cx,gy-14),(cx,gy+52),(cx+82,gy)],fill=(64,180,105),outline=(70,170,100),width=4)
        gear(d,cx,gy-52,30,(240,250,235))
        for i in range(6): flower(d,110+i*58,gy-2,(170,245,190),10)
    elif "semitrappola" in n:
        d.ellipse([cx-96,gy-150,cx+96,gy-6],fill=(150,205,110),outline=(96,160,72),width=4)
        d.pieslice([cx-96,gy-196,cx+96,gy-4],200,340,fill=(120,190,92),outline=(96,160,72),width=4)
        for i in range(9):
            x=cx-76+i*19
            d.polygon([(x,gy-118),(x+10,gy-76),(x+19,gy-118)],fill=(255,250,235))
        d.line([(cx,gy-150),(cx,gy-208)],fill=(96,160,72),width=8)
        flower(d,cx,gy-224,(250,220,110),17); flowers(d,rng,10,382)
    elif "confinamento" in n:
        veg_man(d,cx,gy-16,0.8)
        for i in range(7):
            x=cx-108+i*36
            d.line([(x,gy+4),(x,gy-252)],fill=(90,96,112),width=9)
        d.line([(cx-122,gy-252),(cx+122,gy-252)],fill=(90,96,112),width=11)
        d.line([(cx-122,gy-120),(cx+122,gy-120)],fill=(90,96,112),width=7)
        d.ellipse([cx-24,gy-142,cx+24,gy-94],fill=(240,205,90),outline=(170,140,60),width=4)
    elif "rosario" in n:
        for i in range(22):
            a=i*math.pi*2/22
            x,y=cx+math.cos(a)*104,gy-150+math.sin(a)*104
            d.ellipse([x-15,y-15,x+15,y+15],fill=(232,110,80),outline=(175,70,52),width=3)
        d.line([(cx,gy-46),(cx,gy+22)],fill=(190,150,80),width=9)
        d.line([(cx-28,gy-22),(cx+28,gy-22)],fill=(190,150,80),width=9)
        sun(d,cx,gy-150,26,(255,240,190))
    elif "olio" in n:
        d.rounded_rectangle([cx-62,gy-196,cx+62,gy],20,fill=(190,200,215),outline=(105,115,135),width=4)
        d.polygon([(cx-30,gy-196),(cx+30,gy-196),(cx+14,gy-248),(cx-14,gy-248)],fill=(150,162,182))
        d.line([(cx+14,gy-248),(cx+92,gy-292)],fill=(150,162,182),width=13)
        d.ellipse([cx+88,gy-306,cx+112,gy-276],fill=(255,205,80))
        gear(d,cx,gy-96,40)
        d.text((cx-30,gy-176),"OLIO",font=ImageFont.truetype(SERIF,26),fill=(80,90,110))
    elif "sacca" in n:
        d.pieslice([cx-105,gy-220,cx+105,gy+24],0,360,fill=(170,125,85),outline=(120,84,52),width=4)
        d.rectangle([cx-42,gy-246,cx+42,gy-196],fill=(140,98,62),outline=(105,72,42),width=3)
        d.line([(cx-58,gy-204),(cx+58,gy-204)],fill=(230,195,110),width=9)
        flower(d,cx,gy-108,(170,245,190),24)
        for i in range(6): flower(d,115+i*56,gy-4,(244,180,205),10)
    elif "treno" in n:
        d.rectangle([52,gy-22,460,gy-12],fill=(110,80,55))
        for x in range(66,452,42): d.rectangle([x,gy-30,x+24,gy-4],fill=(140,105,66))
        d.rounded_rectangle([92,gy-150,420,gy-30],22,fill=(96,170,105),outline=(58,120,66),width=4)
        for x in (140,220,300,372):
            d.rounded_rectangle([x-30,gy-136,x+30,gy-76],10,fill=(205,238,250),outline=(90,140,160),width=3)
            flower(d,x,gy-104,(244,120,170),17)
        for x in (140,372):
            d.ellipse([x-34,gy-58,x+34,gy+8],fill=(70,66,72)); d.ellipse([x-13,gy-37,x+13,gy-13],fill=(190,190,198))
        for i in range(5): flower(d,90+i*82,gy-178-(i%2)*24,(250,150,190),16)
    elif "frassino" in n:
        tree(d,cx,gy,1.45)
        d.line([(cx+54,gy-252),(cx+118,gy-300)],fill=(100,74,46),width=9)
        d.line([(cx+112,gy-298),(cx+112,gy-196)],fill=(190,160,110),width=5)
        d.ellipse([cx+86,gy-200,cx+138,gy-146],outline=(190,160,110),width=6)
        for x,y in [(150,250),(360,225),(405,300)]: flower(d,x,y,(250,240,200),12)
    elif "tempio" in n:
        for x in (120,190,322,392): d.rectangle([x-17,gy-210,x+17,gy],fill=(242,232,208),outline=(170,150,115),width=3)
        d.polygon([(78,gy-208),(cx,gy-300),(434,gy-208)],fill=(250,205,90),outline=(190,145,50),width=4)
        flower(d,cx,gy-112,(255,190,60),58)
        d.ellipse([cx-25,gy-137,cx+25,gy-87],fill=(130,84,40))
    elif "vegefabbrica" in n:
        house(d,cx,gy,250,170,wall=(150,190,140),roof=(90,130,84))
        d.rectangle([cx+92,gy-310,cx+136,gy-160],fill=(120,150,116),outline=(80,110,78),width=3)
        for i in range(4): flower(d,cx+114+(i%2)*28-14,gy-336-i*26,(170,245,170),17)
        gear(d,cx-70,gy-84,38); veg_man(d,cx+62,gy-14,0.58)
    elif "bonosma" in n:
        veg_man(d,cx,gy,1.55)
        for a in range(0,360,45):
            x=cx+math.cos(math.radians(a))*150; y=gy-180+math.sin(math.radians(a))*112
            flower(d,x,y,(250,170,210),17)
        d.ellipse([cx-58,gy-252,cx+58,gy-168],outline=(250,220,120),width=7)
    elif "florastasia" in n:
        humanoid(d,cx,gy,1.35,cloth=(110,185,105),hat=(250,170,210))
        for x,y,r in [(120,300,30),(392,285,36),(160,190,22),(360,175,24)]: flower(d,x,y,(250,150,205),r)
        d.ellipse([cx-92,gy-318,cx+92,gy-238],outline=(255,225,130),width=7)
    elif "bollicine" in n or "bolle" in n:
        for x,y,r in [(150,340,58),(265,275,76),(385,345,52),(330,180,40),(170,190,34)]:
            d.ellipse([x-r,y-r,x+r,y+r],fill=(190,238,205),outline=(110,190,140),width=4)
            flower(d,x,y,(250,170,210),max(12,r//3))
    elif "evolving" in n or "perfect machine" in n:
        big="perfect" in n or "0.2" in n
        robot(d,cx,gy,1.5 if big else 1.18)
        gear(d,cx-128,gy-70,34); gear(d,cx+128,gy-70,34)
        if big:
            d.ellipse([cx-96,gy-330,cx+96,gy-252],outline=(255,220,110),width=8)
            for a in range(0,360,60):
                x=cx+math.cos(math.radians(a))*150; y=gy-190+math.sin(math.radians(a))*105
                d.polygon([(x,y-18),(x+8,y),(x,y+18),(x-8,y)],fill=(255,230,140))
    elif "mk ii" in n:
        humanoid(d,cx,gy,1.28,cloth=(120,150,180),hat=(90,105,125))
        gear(d,cx+112,gy-92,42); d.line([(cx-70,gy-150),(cx-132,gy-238)],fill=(120,130,145),width=11)
        d.ellipse([cx-154,gy-264,cx-112,gy-222],outline=(150,160,175),width=8)
    elif "rottami" in n:
        for x,y,w,h,c in [(120,390,150,44,(150,155,165)),(250,360,170,48,(120,128,140)),(170,322,130,42,(175,180,190))]:
            d.rounded_rectangle([x-w//2,y-h//2,x+w//2,y+h//2],12,fill=c,outline=(90,96,108),width=3)
        gear(d,cx-70,gy-118,36); gear(d,cx+82,gy-96,28,(170,175,185))
        d.line([(cx,gy-150),(cx+36,gy-226)],fill=(110,118,130),width=8)
        d.ellipse([cx+22,gy-248,cx+58,gy-212],fill=(250,210,90))
    elif "aberrazione" in n:
        d.line([(cx,gy),(cx-16,gy-150),(cx+22,gy-268)],fill=(235,228,205),width=17)
        for dx,dy in [(-110,-210),(105,-238),(-82,-128),(92,-112)]:
            d.line([(cx,gy-190),(cx+dx,gy+dy)],fill=(235,228,205),width=11)
            d.ellipse([cx+dx-15,gy+dy-15,cx+dx+15,gy+dy+15],fill=(250,240,215))
        d.ellipse([cx-30,gy-322,cx+42,gy-250],fill=(245,238,218),outline=(190,175,145),width=3)
        d.ellipse([cx-8,gy-300,cx+8,gy-284],fill=(40,36,34)); d.ellipse([cx+16,gy-292,cx+30,gy-278],fill=(40,36,34))
    elif "cubo di pseudohumus" in n:
        d.polygon([(cx-105,gy-190),(cx,gy-252),(cx+105,gy-190),(cx+105,gy-36),(cx,gy+24),(cx-105,gy-36)],fill=(105,190,130),outline=(62,135,84),width=5)
        d.line([(cx-105,gy-190),(cx,gy-128),(cx+105,gy-190)],fill=(62,135,84),width=4)
        d.line([(cx,gy-128),(cx,gy+24)],fill=(62,135,84),width=4)
        flower(d,cx,gy-96,(245,255,235),27)
    elif "fiore di pietra" in n:
        d.polygon([(cx-70,gy),(cx-44,gy-120),(cx+48,gy-120),(cx+74,gy)],fill=(150,148,144),outline=(105,103,100),width=4)
        for a in range(0,360,60):
            x=cx+math.cos(math.radians(a))*62; y=gy-190+math.sin(math.radians(a))*52
            d.ellipse([x-34,y-24,x+34,y+24],fill=(175,172,168),outline=(120,118,114),width=3)
        d.ellipse([cx-26,gy-216,cx+26,gy-164],fill=(205,200,190))
    elif "poltiglia" in n:
        d.ellipse([cx-165,gy-105,cx+165,gy+18],fill=(205,105,105),outline=(160,70,72),width=4)
        for x,y,r in [(150,365,34),(260,338,44),(372,368,30),(315,398,26)]:
            d.ellipse([x-r,y-r//2,x+r,y+r//2],fill=(225,135,130))
        d.ellipse([cx-18,gy-128,cx+18,gy-92],fill=(255,246,235)); d.ellipse([cx-7,gy-117,cx+7,gy-103],fill=(50,40,42))
    else:
        # unique seeded fairytale emblem (should not happen for known cards)
        r=random.Random(name)
        for i in range(7):
            flower(d,90+r.random()*330,220+r.random()*160,(244,150,205),14)
        tree(d,cx,gy,1.0)

def fit_font(text,maxw,size=34):
    while size>15:
        f=ImageFont.truetype(SERIF,size)
        if ImageDraw.Draw(Image.new("RGB",(4,4))).textlength(text,font=f)<=maxw: return f
        size-=2
    return ImageFont.truetype(SERIF,15)

def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines

def make_card(c):
    img=Image.new("RGB",(W,H),(246,238,218)); d=ImageDraw.Draw(img)
    ids=identity(c)
    # fascia laterale: split by identity colors
    seg=H//len(ids)
    for i,k in enumerate(ids):
        d.rectangle([0,i*seg,16,(i+1)*seg if i<len(ids)-1 else H],fill=EL[k])
    d.rectangle([16,0,W-1,H-1],outline=(22,20,18),width=7)
    # banner
    d.rounded_rectangle([52,22,460,84],14,fill=(238,228,204),outline=(90,78,58),width=3)
    for x in (52,460):
        d.ellipse([x-13,40,x+13,66],fill=(150,140,125),outline=(90,78,58),width=2)
    f=fit_font(c["name"],372,34)
    tw=d.textlength(c["name"],font=f)
    d.text(((W-tw)/2+8,53),c["name"],font=f,fill=(40,34,28),anchor="lm")
    # element symbol
    d.ellipse([462,18,502,58],fill=EL[ids[0]],outline=(60,50,40),width=3)
    sf=ImageFont.truetype(SERIF,17)
    d.text((482,38),SYM[ids[0]][0],font=sf,fill=(255,255,255),anchor="mm")
    # illustration
    rng=random.Random(c["name"])
    motif(d,c["name"],rng)
    d.rectangle([36,120,476,430],outline=(70,58,44),width=4)
    # type + pips
    tf=ImageFont.truetype(SERIF_R,25)
    d.text((44,448),c["kind"],font=tf,fill=(50,44,36))
    x=468
    pips=[]
    src=c["prod"] if c["kind"]=="Terreno" else c["cost"]
    for k,v in src.items(): pips += [k]*v
    for k in reversed(pips):
        d.ellipse([x-26,446,x,472],fill=EL[k] if k!="Generico" else (238,238,238),outline=(70,64,56),width=3)
        x-=32
    # description box
    d.rounded_rectangle([40,486,472,676],10,fill=(250,246,232),outline=(35,32,28),width=5)
    bf=ImageFont.truetype(SERIF_R,23)
    lines=wrap(d,c["text"],bf,396)[:6]
    y=506
    for ln in lines:
        tw=d.textlength(ln,font=bf)
        d.text(((W-tw)/2+8,y),ln,font=bf,fill=(52,46,38))
        y+=30
    if c["kind"]=="Creatura":
        for i,val in enumerate([c["atk"],c["hp"]]):
            x0=40+i*54
            d.rectangle([x0,640,x0+48,688],fill=(22,20,18))
            d.text((x0+24,664),str(val),font=ImageFont.truetype(SERIF,30),fill=(255,255,255),anchor="mm")
    return img

def main():
    cards=parse_cards()
    assert len(cards)==65, len(cards)
    out=os.path.join(ROOT,"assets/cards"); os.makedirs(out,exist_ok=True)
    seen={}
    for c in cards:
        img=make_card(c)
        path=os.path.join(out,slug(c["name"])+".png")
        img.save(path)
        seen[c["name"]]=path
    print("generated",len(seen),"unique faces")

if __name__=="__main__":
    main()
