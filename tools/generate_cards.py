#!/usr/bin/env python3
"""Facce carta uniche: ogni carta ha illustrazione propria, nessuna condivisa."""
import math, os, re, random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
# Palette identita' di mana (Leonardo): Meccanico MARRONE, generiche neutre/grigie.
EL = {"Sangue":(196,32,44),"Luce":(222,168,32),"Meccanico":(141,88,42),
      "Mente":(45,95,205),"Botanico":(43,145,74),"Generico":(138,135,128)}
SYM = {"Sangue":"S","Luce":"L","Meccanico":"M","Mente":"Me","Botanico":"B","Generico":"G"}
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

def slug(n):
    import unicodedata
    n=unicodedata.normalize("NFKD",n.lower()).encode("ascii","ignore").decode()
    out="".join(c if c.isalnum() else "_" for c in n)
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
        prod={}; slots=0
        pm=re.search(r'\{((?:"\w+":\d+,?)*)\},(\d+)(?:,|\))',line)
        if kind=="Terreno" and pm:
            for k,v in re.findall(r'"(\w+)":(\d+)',pm.group(1)): prod[k]=int(v)
            slots=int(pm.group(2))
        cards.append(dict(name=name,kind=kind,cost=cost,text=text,
                          atk=int(atk or 0),hp=int(hp or 0),prod=prod,slots=slots))
    return cards

def identity(c):
    # Identita' come in gioco (main.gd): elementi del costo/produzione, Generico
    # escluso se c'e' un elemento; generica pura = ["Generico"] (neutra).
    ids=[k for k in c["cost"] if k!="Generico"]
    for k in c["prod"]:
        if k not in ids: ids.append(k)
    return ids or ["Generico"]

def _mix(a,b,t):
    return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))

def _lum(c):
    def f(v):
        v=v/255.0
        return v/12.92 if v<=0.03928 else ((v+0.055)/1.055)**2.4
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])

def _contrast(a,b):
    la,lb=_lum(a),_lum(b)
    return (max(la,lb)+0.05)/(min(la,lb)+0.05)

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
    # --- carte nuove Leonardo 2026-12-20: motivi propri ---
    if name=="Camera di prismi":
        d.rectangle([cx-130,gy-230,cx+130,gy],fill=(185,220,250),outline=(90,140,210),width=6)
        for i,c in enumerate([(120,180,255),(250,150,190),(140,240,190),(255,225,120)]):
            x=cx-105+i*70
            d.polygon([(x,gy-300),(x-26,gy-225),(x+26,gy-225)],fill=c,outline=(255,255,255),width=3)
        d.line([(cx-190,gy-285),(cx,gy-140)],fill=(255,250,220),width=7)
        for i,c in enumerate([(240,110,110),(120,230,150),(130,170,255)]):
            d.line([(cx,gy-140),(cx+190,gy-205+i*55)],fill=c,width=6)
        d.ellipse([cx-42,gy-150,cx+42,gy-45],fill=(90,110,170))
        d.ellipse([cx-16,gy-118,cx-4,gy-104],fill=(255,255,255)); d.ellipse([cx+6,gy-118,cx+18,gy-104],fill=(255,255,255))
    elif name=="Fantasma della spazzatura":
        d.ellipse([cx-105,gy-235,cx+105,gy-15],fill=(45,50,66),outline=(25,28,40),width=5)
        d.rectangle([cx-40,gy-258,cx+40,gy-228],fill=(120,125,140))
        for dx in (-38,38):
            d.ellipse([cx+dx-24,gy-185,cx+dx+24,gy-140],fill=(245,248,255))
            d.ellipse([cx+dx-8,gy-172,cx+dx+8,gy-154],fill=(30,40,80))
        d.arc([cx-35,gy-120,cx+35,gy-70],15,165,fill=(200,220,255),width=6)
        for i,c in enumerate([(220,90,85),(115,190,230),(245,210,90),(140,220,150),(240,150,200)]):
            x=cx-150+i*68
            d.rectangle([x,gy-52,x+34,gy],fill=c,outline=(90,90,100),width=3)
            d.ellipse([x,gy-60,x+34,gy-44],fill=(225,228,235))
    elif name=="Fantamasma":
        d.ellipse([cx-95,gy-250,cx+95,gy-55],fill=(225,238,255),outline=(150,185,240),width=5)
        for i in range(5):
            x=cx-80+i*40
            d.ellipse([x-24,gy-85,x+24,gy-28],fill=(225,238,255))
        for dx in (-40,40):
            d.ellipse([cx+dx-30,gy-205,cx+dx+30,gy-150],outline=(70,90,140),width=6)
            d.ellipse([cx+dx-8,gy-186,cx+dx+8,gy-168],fill=(35,55,110))
        d.line([(cx-10,gy-178),(cx+10,gy-178)],fill=(70,90,140),width=5)
        d.rectangle([cx+88,gy-165,cx+150,gy-45],fill=(245,235,205),outline=(190,165,110),width=4)
        for i in range(4): d.line([(cx+98,gy-140+i*24),(cx+140,gy-140+i*24)],fill=(150,130,90),width=3)
        d.ellipse([cx-20,gy-300,cx+20,gy-262],fill=(140,200,255))
    elif name=="Legge caldaica":
        d.rectangle([cx-95,gy-265,cx+95,gy-20],fill=(105,125,215),outline=(65,85,165),width=6)
        for i in range(6):
            d.line([(cx-62,gy-225+i*32),(cx+62,gy-225+i*32)],fill=(255,235,160),width=6)
        d.ellipse([cx-34,gy-325,cx+34,gy-258],fill=(140,200,255),outline=(255,255,255),width=4)
        for i in range(3):
            x=cx-150+i*105
            d.rectangle([x,gy-58,x+62,gy],fill=(250,248,240),outline=(170,175,190),width=3)
    elif name=="Multa mentale":
        d.polygon([(cx-80,gy-270),(cx+85,gy-245),(cx+70,gy-25),(cx-90,gy-45)],fill=(250,248,240),outline=(175,178,190),width=5)
        for i in range(5):
            d.line([(cx-52,gy-218+i*30),(cx+52,gy-208+i*30)],fill=(115,122,148),width=5)
        d.ellipse([cx+18,gy-105,cx+88,gy-38],fill=(228,90,85))
        d.line([(cx+34,gy-72),(cx+72,gy-72)],fill=(255,248,238),width=8)
        d.ellipse([cx-165,gy-72,cx-105,gy-12],fill=(255,217,102),outline=(205,165,60),width=4)
        d.text((cx-142,gy-58),"1",fill=(150,110,30))
    elif name=="Cristallo di Botan":
        d.polygon([(cx,gy-300),(cx-62,gy-120),(cx-30,gy),(cx+34,gy),(cx+66,gy-125)],fill=(115,190,255),outline=(235,248,255),width=5)
        d.polygon([(cx,gy-300),(cx-62,gy-120),(cx,gy-95)],fill=(165,220,255))
        for sx in (-1,1):
            x=cx+sx*105
            d.polygon([(x,gy-185),(x-38,gy-70),(x-16,gy),(x+20,gy),(x+40,gy-75)],fill=(150,210,255),outline=(235,248,255),width=4)
        d.ellipse([cx-26,gy-185,cx+26,gy-132],fill=(225,245,255))
        for i in range(8):
            x=cx-170+i*48; d.line([(x,gy-255+(i%3)*28),(x+14,gy-238+(i%3)*28)],fill=(255,255,255),width=4)
    elif name=="Levitazione":
        d.ellipse([cx-58,gy-285,cx+58,gy-172],fill=(210,230,255),outline=(255,255,255),width=4)
        for i in range(3):
            r=105-i*20; y=gy-95-i*48
            d.ellipse([cx-r,y-26,cx+r,y+26],outline=(140,200,255),width=7)
        d.line([(cx-165,gy-60),(cx-45,gy-180),(cx+95,gy-225)],fill=(140,200,255),width=7)
        d.polygon([(cx+95,gy-225),(cx+62,gy-198),(cx+118,gy-192)],fill=(140,200,255))
        d.rectangle([cx-150,gy-38,cx-82,gy],fill=(250,248,240),outline=(170,175,190),width=3)
    elif name=="Agorrare":
        d.ellipse([cx-118,gy-285,cx+118,gy-50],fill=(40,55,125),outline=(140,200,255),width=8)
        d.ellipse([cx-78,gy-245,cx+78,gy-90],fill=(90,140,235))
        d.rectangle([cx-34,gy-225,cx+38,gy-118],fill=(250,248,240),outline=(170,175,190),width=3)
        for i in range(8):
            import math as _m
            a=i*_m.pi/4
            d.line([(cx+_m.cos(a)*128,gy-168+_m.sin(a)*128),(cx+_m.cos(a)*158,gy-168+_m.sin(a)*158)],fill=(140,200,255),width=6)
    elif name=="Torre di controllo":
        d.rectangle([cx-62,gy-235,cx+62,gy],fill=(130,148,185),outline=(90,105,145),width=5)
        d.rectangle([cx-88,gy-262,cx+88,gy-222],fill=(100,120,168))
        d.ellipse([cx-62,gy-360,cx+62,gy-240],fill=(245,248,255),outline=(160,185,225),width=4)
        d.ellipse([cx-30,gy-332,cx+30,gy-270],fill=(75,140,245))
        d.ellipse([cx-13,gy-316,cx+13,gy-288],fill=(20,30,75))
        d.line([(cx,gy-360),(cx,gy-405)],fill=(150,165,195),width=6)
        d.ellipse([cx-13,gy-422,cx+13,gy-396],fill=(242,102,97))
        for i in range(5):
            x=cx-72+i*36
            d.ellipse([x-12,gy-205,x+12,gy-182],fill=(140,200,255))
        for i in range(3):
            d.rectangle([cx-30,gy-150+i*48,cx+30,gy-122+i*48],fill=(255,225,128))
    elif name=="Osservare il noumeno":
        d.ellipse([cx-105,gy-320,cx+105,gy-130],fill=(245,248,255),outline=(170,200,240),width=5)
        d.ellipse([cx-52,gy-282,cx+52,gy-180],fill=(100,160,250))
        d.ellipse([cx-25,gy-258,cx+25,gy-208],fill=(20,30,80))
        d.ellipse([cx-8,gy-268,cx+10,gy-250],fill=(255,255,255))
        for i in range(6):
            x=cx-178+i*62
            d.rectangle([x,gy-72,x+46,gy-4],fill=(250,248,240),outline=(170,175,190),width=3)
            d.line([(x+9,gy-52),(x+37,gy-52)],fill=(150,165,200),width=3)
    elif name=="Agorà dell'agape":
        d.ellipse([cx-185,gy-55,cx+185,gy+22],fill=(235,222,185),outline=(190,170,130),width=5)
        for i in range(7):
            x=cx-150+i*50
            d.rectangle([x-11,gy-215,x+11,gy-38],fill=(248,244,232),outline=(200,188,160),width=3)
            d.ellipse([x-17,gy-238,x+17,gy-208],fill=(225,210,180))
        d.rectangle([cx-178,gy-262,cx+178,gy-232],fill=(225,210,180),outline=(190,170,130),width=4)
        d.ellipse([cx-52,gy-180,cx+2,gy-122],fill=(250,140,158))
        d.ellipse([cx-2,gy-180,cx+52,gy-122],fill=(250,140,158))
        d.polygon([(cx-48,gy-142),(cx+48,gy-142),(cx,gy-62)],fill=(245,125,145))
        flowers(d,rng,14)
    elif name=="Drago volante dei novi pensieri":
        d.ellipse([cx-115,gy-190,cx+80,gy-70],fill=(100,160,245),outline=(70,120,210),width=5)
        d.ellipse([cx+62,gy-225,cx+158,gy-130],fill=(115,175,255))
        d.polygon([(cx+145,gy-185),(cx+205,gy-158),(cx+142,gy-135)],fill=(130,190,255))
        d.ellipse([cx+102,gy-198,cx+120,gy-180],fill=(25,40,100))
        for sx in (-1,1):
            d.polygon([(cx-20,gy-175),(cx-95,gy-300 if sx<0 else gy-285),(cx+45,gy-205)],fill=(250,242,220),outline=(210,195,165),width=4)
        d.line([(cx-105,gy-125),(cx-195,gy-195)],fill=(100,160,245),width=18)
        d.polygon([(cx-195,gy-195),(cx-228,gy-158),(cx-178,gy-150)],fill=(140,200,255))
        for i in range(3):
            r=17+i*11; x=cx+150+i*42; y=gy-262-i*38
            d.ellipse([x-r,y-r,x+r,y+r],fill=(232,244,255),outline=(170,205,250),width=3)
    elif name=="Sismocronimetro alato":
        d.ellipse([cx-92,gy-262,cx+92,gy-78],fill=(250,248,240),outline=(215,180,100),width=9)
        import math as _m
        for i in range(12):
            a=i*_m.pi/6
            d.ellipse([cx+_m.cos(a)*66-5,gy-170+_m.sin(a)*66-5,cx+_m.cos(a)*66+5,gy-170+_m.sin(a)*66+5],fill=(75,82,102))
        d.line([(cx,gy-170),(cx+42,gy-212)],fill=(65,72,95),width=8)
        d.line([(cx,gy-170),(cx-20,gy-118)],fill=(218,90,85),width=7)
        for sx in (-1,1):
            d.polygon([(cx+sx*82,gy-215),(cx+sx*205,gy-285),(cx+sx*185,gy-180),(cx+sx*88,gy-165)],fill=(200,210,230),outline=(150,165,195),width=4)
        d.ellipse([cx-30,gy-335,cx+30,gy-278],outline=(215,180,100),width=8)
        d.line([(cx-170,gy-38),(cx-90,gy-62),(cx-30,gy-30),(cx+35,gy-78),(cx+95,gy-36),(cx+175,gy-58)],fill=(218,90,85),width=6)
    elif name=="Pietra di Howller":
        d.polygon([(cx-110,gy),(cx-88,gy-150),(cx-25,gy-215),(cx+62,gy-195),(cx+112,gy-95),(cx+88,gy)],fill=(135,140,155),outline=(95,100,118),width=5)
        for dx in (-38,38):
            d.ellipse([cx+dx-16,gy-150,cx+dx+16,gy-118],fill=(140,200,255))
        d.polygon([(cx,gy-315),(cx-42,gy-205),(cx+42,gy-205)],fill=(115,190,255),outline=(235,248,255),width=4)
        d.arc([cx-42,gy-105,cx+42,gy-45],15,165,fill=(80,86,105),width=7)
        for i in range(6):
            x=cx-165+i*62; d.line([(x,gy-255+(i%2)*30),(x+16,gy-238+(i%2)*30)],fill=(255,255,255),width=4)
    elif name=="Banca di mana":
        d.rectangle([cx-145,gy-225,cx+145,gy],fill=(175,170,155),outline=(130,125,110),width=6)
        d.rectangle([cx-165,gy-262,cx+165,gy-218],fill=(140,134,118))
        for sx in (-1,1):
            d.rectangle([cx+sx*122-16,gy-218,cx+sx*122+16,gy],fill=(235,228,210),outline=(190,180,155),width=3)
        d.ellipse([cx-78,gy-205,cx+78,gy-48],fill=(198,185,140),outline=(150,138,100),width=7)
        d.ellipse([cx-42,gy-170,cx+42,gy-85],outline=(245,210,102),width=9)
        for i,c in enumerate([(140,200,255),(155,242,165),(255,217,102)]):
            x=cx-118+i*82
            d.rectangle([x,gy-34,x+62,gy-4],fill=c,outline=(255,255,255),width=3)
        d.ellipse([cx-28,gy-330,cx+28,gy-274],fill=(140,200,255))
    elif name=="Manipolazione":
        for sx in (-1,1):
            d.ellipse([cx+sx*105-52,gy-255,cx+sx*105+52,gy-105],fill=(210,220,245),outline=(150,170,215),width=5)
            for f in range(3):
                d.line([(cx+sx*62,gy-150+f*22),(cx+sx*22,gy-122+f*26)],fill=(210,220,245),width=13)
        d.ellipse([cx-58,gy-225,cx+58,gy-110],fill=(140,200,255),outline=(235,248,255),width=4)
        d.ellipse([cx-24,gy-192,cx+24,gy-145],fill=(225,245,255))
        for i in range(5):
            d.line([(cx,gy-168),(cx-120+i*60,gy-305)],fill=(140,200,255),width=5)
    elif name=="Legge imparziale":
        d.line([(cx,gy),(cx,gy-300)],fill=(198,173,108),width=12)
        d.line([(cx-165,gy-278),(cx+165,gy-278)],fill=(198,173,108),width=10)
        d.ellipse([cx-24,gy-345,cx+24,gy-298],fill=(255,225,128),outline=(205,165,60),width=4)
        for sx in (-1,1):
            d.line([(cx+sx*165,gy-278),(cx+sx*118,gy-188)],fill=(165,148,108),width=5)
            d.line([(cx+sx*165,gy-278),(cx+sx*212,gy-188)],fill=(165,148,108),width=5)
            d.ellipse([cx+sx*165-72,gy-202,cx+sx*165+72,gy-158],fill=(235,205,115),outline=(190,155,70),width=4)
            d.ellipse([cx+sx*165-30,gy-232,cx+sx*165+30,gy-176],fill=(255,217,102),outline=(205,165,60),width=3)
        d.ellipse([cx-78,gy-28,cx+78,gy+8],fill=(178,158,108))
    elif name=="Sfondacatrami":
        d.line([(cx-145,gy-35),(cx+62,gy-235)],fill=(140,102,66),width=20)
        d.polygon([(cx+35,gy-285),(cx+150,gy-225),(cx+105,gy-145),(cx-5,gy-200)],fill=(108,112,128),outline=(75,80,95),width=5)
        d.ellipse([cx-175,gy-78,cx+25,gy+8],fill=(36,36,46))
        for i in range(5):
            x=cx-140+i*42
            d.ellipse([x-17,gy-98-(i%2)*18,x+17,gy-64-(i%2)*18],fill=(52,52,66))
        d.rectangle([cx+92,gy-118,cx+168,gy-28],fill=(245,238,220),outline=(190,175,140),width=4)
        d.line([(cx+108,gy-88),(cx+152,gy-88)],fill=(200,120,90),width=5)
    elif "maiale" in n and "parassita" not in n:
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
    elif name=="Ripristino del Paesaggio":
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

    elif "organigramma" in n:
        d.ellipse([cx-34,150,cx+34,218],fill=(90,140,240),outline=(50,90,190),width=4)
        for i,x in enumerate([130,256,382]):
            d.line([(cx,218),(x,268)],fill=(90,120,200),width=6)
            d.rounded_rectangle([x-52,268,x+52,330],10,fill=(238,242,252),outline=(90,120,200),width=4)
            for j,xx in enumerate([x-34,x+34]):
                d.line([(x,330),(xx,368)],fill=(120,150,215),width=5)
                d.ellipse([xx-17,368,xx+17,402],fill=(150,185,250))
        flower(d,96,392,(150,185,250),13); flower(d,420,392,(150,185,250),13)
    elif "angelus" in n:
        sun(d,cx,190,44,(255,238,175))
        for sx in (-1,1):
            for i in range(4):
                d.polygon([(cx+sx*40,250+i*8),(cx+sx*(150+i*22),190+i*34),(cx+sx*52,300+i*10)],fill=(252,250,242),outline=(205,195,170))
        d.polygon([(cx-42,398),(cx-26,268),(cx+26,268),(cx+42,398)],fill=(250,246,232),outline=(190,175,145),width=3)
        d.ellipse([cx-30,208,cx+30,268],fill=(248,222,190),outline=(190,160,120),width=3)
        d.ellipse([cx-52,150,cx+52,182],outline=(250,205,80),width=8)
        d.ellipse([cx-16,302,cx+16,334],fill=(255,214,80))
    elif "decafantasia" in n:
        for i in range(5):
            x=120+i*68
            d.rounded_rectangle([x-30,250,x+30,345],8,fill=(250,248,240),outline=(120,140,200),width=3)
            flower(d,x,292,(120,165,250),15)
        d.ellipse([cx-62,150,cx+62,222],fill=(255,255,255),outline=(80,120,210),width=5)
        d.ellipse([cx-26,164,cx+26,214],fill=(70,115,235)); d.ellipse([cx-10,178,cx+10,198],fill=(25,35,80))
    elif "prione" in n:
        for i in range(11):
            x=cx+math.cos(i*0.9)*(46+(i%3)*38); y=285+math.sin(i*1.4)*72
            d.ellipse([x-30,y-30,x+30,y+30],fill=(140,215,120),outline=(85,165,75),width=3)
        d.ellipse([cx-48,215,cx+48,310],fill=(165,230,140),outline=(85,165,75),width=4)
        for dx in (-18,18): d.ellipse([cx+dx-7,250,cx+dx+7,264],fill=(35,70,35))
        d.arc([cx-24,262,cx+24,300],15,165,fill=(60,120,55),width=5)
    elif "nanoparticella" in n:
        d.ellipse([cx-58,222,cx+58,338],fill=(170,215,255),outline=(90,150,230),width=5)
        for r in (86,112,138):
            d.ellipse([cx-r,280-r*0.62,cx+r,280+r*0.62],outline=(110,170,245),width=6)
        d.rounded_rectangle([360,330,432,402],14,fill=(252,250,244),outline=(120,130,160),width=4)
        for dx,dy in [(382,352),(410,352),(396,378)]:
            d.ellipse([dx-9,dy-9,dx+9,dy+9],fill=(60,90,180))
    elif "obliterare" in n:
        d.ellipse([cx-105,175,cx+105,385],outline=(80,125,240),width=16)
        d.line([(cx-82,198),(cx+82,362)],fill=(225,90,85),width=20)
        d.line([(cx+82,198),(cx-82,362)],fill=(225,90,85),width=20)
        d.ellipse([cx-30,250,cx+30,310],fill=(35,50,120))
    elif "necronegoziare" in n:
        d.ellipse([cx-52,155,cx+52,260],fill=(242,238,228),outline=(170,165,150),width=4)
        for dx in (-22,22): d.ellipse([cx+dx-12,195,cx+dx+12,222],fill=(45,48,70))
        d.polygon([(cx-8,232),(cx+8,232),(cx,252)],fill=(170,165,150))
        for sx in (-1,1):
            d.line([(cx+sx*120,300),(cx+sx*28,352)],fill=(238,205,170),width=30)
        d.ellipse([cx-34,330,cx+34,382],fill=(248,222,190),outline=(190,160,120),width=3)
        for i in range(4): d.ellipse([150+i*58,392,186+i*58,424],fill=(255,214,80),outline=(205,165,60),width=3)
    elif "periodo" in n:
        d.rounded_rectangle([150,150,362,398],12,fill=(253,251,244),outline=(150,160,190),width=4)
        for i in range(4):
            y=195+i*42; d.line([(185,y),(327,y)],fill=(120,155,235),width=9)
        d.ellipse([300,338,338,376],fill=(70,115,240))
    elif "rimorso" in n:
        d.ellipse([cx-88,165,cx+88,365],fill=(165,195,250),outline=(100,140,225),width=5)
        for dx in (-34,34):
            d.ellipse([cx+dx-11,238,cx+dx+11,260],fill=(45,70,140))
            d.line([(cx+dx,262),(cx+dx,305)],fill=(110,165,245),width=8)
        d.arc([cx-36,300,cx+36,352],195,345,fill=(60,95,180),width=7)
        for i in range(5): flower(d,105+i*76,400,(150,185,250),11)
    elif "microrivelazione" in n:
        sun(d,cx,185,40,(255,240,180))
        d.polygon([(cx-24,215),(cx+24,215),(cx+105,398),(cx-105,398)],fill=(255,240,190))
        for i in range(4):
            x=125+i*88
            d.rounded_rectangle([x-32,322,x+32,408],8,fill=(252,250,242),outline=(150,140,110),width=3)
            flower(d,x,362,(150,185,250),14)
    elif "ricerca del povero" in n:
        humanoid(d,190,398,0.95,cloth=(130,125,115),hat=(105,100,92))
        d.ellipse([300,225,408,333],outline=(165,135,80),width=13)
        d.line([(385,318),(445,392)],fill=(130,100,60),width=15)
        d.rounded_rectangle([318,258,390,352],8,fill=(90,140,240),outline=(55,95,190),width=4)
        d.line([(354,258),(354,352)],fill=(240,235,215),width=5)
    elif "sentinella" in n:
        d.rectangle([cx-58,330,cx+58,402],fill=(175,180,195),outline=(110,118,140),width=4)
        d.rounded_rectangle([cx-52,205,cx+52,335],16,fill=(145,165,220),outline=(90,115,185),width=4)
        d.ellipse([cx-42,128,cx+42,212],fill=(205,212,230),outline=(130,142,175),width=4)
        d.ellipse([cx-15,158,cx+15,188],fill=(80,140,255))
        d.ellipse([cx-58,96,cx+58,126],outline=(130,175,255),width=8)
        d.line([(cx+88,402),(cx+104,150)],fill=(120,90,55),width=9)
        d.polygon([(cx+88,150),(cx+120,150),(cx+104,96)],fill=(215,224,240))
    elif "macchina per le macchine" in n:
        house(d,cx,398,250,165,wall=(185,198,228),roof=(95,125,195))
        gear(d,165,300,46); gear(d,cx,238,38,(150,180,245)); gear(d,352,305,50,(190,175,130))
        d.ellipse([cx-34,320,cx+34,392],fill=(170,215,255),outline=(100,160,230),width=4)
        d.ellipse([cx-15,342,cx+15,372],fill=(90,150,255))
    elif "congegno" in n:
        d.rounded_rectangle([cx-82,215,cx+82,398],20,fill=(210,216,228),outline=(120,130,155),width=5)
        d.ellipse([cx-42,258,cx+42,342],fill=(238,120,128),outline=(190,80,90),width=4)
        d.rectangle([cx-10,272,cx+10,328],fill=(255,250,240)); d.rectangle([cx-30,290,cx+30,310],fill=(255,250,240))
        d.line([(cx+60,225),(cx+128,150)],fill=(140,150,175),width=9)
        d.ellipse([cx+112,128,cx+148,164],fill=(130,235,150))
        for sx in (-1,1): d.ellipse([cx+sx*52-24,382,cx+sx*52+24,424],fill=(105,112,135))
    elif "mangiapietrame" in n:
        d.ellipse([cx-125,205,cx+125,398],fill=(155,152,148),outline=(105,102,98),width=5)
        d.ellipse([cx-78,292,cx+78,378],fill=(70,66,74))
        for i in range(8):
            x=cx-70+i*20; d.polygon([(x,300),(x+10,342),(x+20,300)],fill=(255,250,238))
        for dx in (-48,48): d.ellipse([cx+dx-11,242,cx+dx+11,264],fill=(45,45,52))
        for i,x in enumerate([95,160,352,418]):
            d.ellipse([x-30,368,x+30,412],fill=(175,172,166),outline=(120,118,112),width=3)
    elif "viadotto" in n:
        for i,x in enumerate([125,256,387]):
            d.arc([x-62,245,x+62,405],180,360,fill=(200,192,175),width=26)
            d.rectangle([x-70,318,x-48,405],fill=(195,188,170)); d.rectangle([x+48,318,x+70,405],fill=(195,188,170))
        d.rectangle([52,218,460,252],fill=(175,168,152),outline=(125,118,102),width=4)
        cols=[(217,38,51),(255,217,51),(140,140,153),(64,115,242),(51,191,77)]
        for i,c in enumerate(cols): d.ellipse([105+i*72,168,141+i*72,204],fill=c,outline=(90,85,75),width=3)
    elif "pulsar" in n:
        d.polygon([(cx-105,398),(cx-60,285),(cx+15,245),(cx+88,300),(cx+110,398)],fill=(140,155,195),outline=(95,112,160),width=4)
        sun(d,cx,198,36,(190,225,255))
        for r in (72,102,132):
            d.ellipse([cx-r,198-r*0.55,cx+r,198+r*0.55],outline=(130,185,255),width=7)
    elif "pietra di legno" in n:
        d.ellipse([cx-105,215,cx+105,402],fill=(175,138,98),outline=(130,98,66),width=5)
        for r in (78,56,34):
            d.ellipse([cx-r,308-r*0.72,cx+r,308+r*0.72],outline=(145,108,72),width=7)
        d.line([(cx+45,232),(cx+88,168)],fill=(110,80,48),width=10)
        flower(d,cx+98,158,(150,220,150),17); flower(d,cx-92,205,(160,205,255),14)
    elif "sentiero" in n:
        for i in range(6):
            x=cx+math.sin(i*1.25)*72; y=398-i*38
            d.ellipse([x-46,y-17,x+46,y+17],fill=(245,236,212),outline=(190,175,145),width=3)
        for i,(x,y) in enumerate([(120,210),(390,190),(160,300),(365,315)]):
            sun(d,x,y,20,(255,232,150))
        tree(d,96,398,0.8); tree(d,420,398,0.72)
    elif "citta del risentimento" in n:
        for i,(x,h) in enumerate([(105,150),(185,225),(270,180),(355,248),(432,160)]):
            d.rectangle([x-36,gy-h,x+36,gy],fill=(118,138,205),outline=(70,90,160),width=3)
            for wy in range(gy-h+24,gy-24,36): d.rectangle([x-14,wy,x+14,wy+19],fill=(255,224,140))
        d.ellipse([cx-30,132,cx+30,192],fill=(140,185,255))
        d.ellipse([cx-11,152,cx+11,174],fill=(45,80,180))
    elif "sala studi" in n:
        house(d,cx,398,285,185,wall=(232,222,200),roof=(95,125,195))
        for i,x in enumerate([150,256,362]):
            d.rectangle([x-42,258,x+42,382],fill=(120,92,62),outline=(85,64,42),width=3)
            for j in range(4):
                d.rectangle([x-34+j*18,278,x-20+j*18,350],fill=[(220,105,100),(90,140,240),(115,200,125),(250,205,90)][j])
        sun(d,cx,168,28,(190,225,255))
    elif "biblioliblioteca" in n:
        for i in range(5):
            x=105+i*76; h=190+((i*53)%70)
            d.rectangle([x-30,gy-h,x+30,gy],fill=[(140,110,195),(90,140,240),(190,120,165)][i%3],outline=(85,75,120),width=3)
            d.rectangle([x-30,gy-h+18,x+30,gy-h+34],fill=(250,244,225))
        d.ellipse([cx-62,128,cx+62,176],outline=(140,185,255),width=9)
        d.ellipse([cx-20,138,cx+20,168],fill=(190,225,255))
    elif "trasmigratore" in n:
        for r,c in [(128,(110,165,250)),(98,(150,195,255)),(68,(200,230,255))]:
            d.ellipse([cx-r,280-r,cx+r,280+r],outline=c,width=14)
        d.ellipse([cx-34,246,cx+34,314],fill=(225,242,255))
        for a in range(0,360,60):
            x=cx+math.cos(math.radians(a))*148; y=280+math.sin(math.radians(a))*148
            flower(d,x,y,(150,200,255),13)
    elif "arciere di mais" in n:
        humanoid(d,205,398,1.02,cloth=(95,165,85),hat=(250,205,70))
        d.arc([300,175,445,385],300,60,fill=(150,110,60),width=13)
        d.line([(372,192),(372,368)],fill=(245,240,220),width=5)
        d.line([(255,280),(425,280)],fill=(215,180,100),width=8)
        d.polygon([(425,262),(462,280),(425,298)],fill=(250,205,75))
        for i in range(4):
            d.ellipse([112,300+i*26,142,344+i*26],fill=(250,210,80),outline=(205,165,55),width=2)
    elif "studioso" in n:
        humanoid(d,cx,398,1.08,cloth=(75,115,215),hat=(60,90,180))
        d.rectangle([cx-128,268,cx-62,362],fill=(70,115,235),outline=(45,80,175),width=4)
        d.line([(cx-95,268),(cx-95,362)],fill=(245,240,220),width=5)
        for dx in (-22,22): d.ellipse([cx+dx-19,218,cx+dx+19,252],outline=(55,58,75),width=5)
        for i in range(4): flower(d,105+i*100,392,(150,195,255),12)
    elif "globo della piramide" in n:
        d.polygon([(cx-140,402),(cx,238),(cx+140,402)],fill=(238,200,115),outline=(190,150,75),width=4)
        d.line([(cx,238),(cx,402)],fill=(205,165,85),width=5)
        d.ellipse([cx-72,128,cx+72,272],fill=(170,215,255),outline=(100,160,230),width=5)
        d.arc([cx-92,158,cx+92,245],15,175,fill=(250,210,90),width=9)
        d.ellipse([cx-16,184,cx+16,216],fill=(80,140,255))
    elif "cava di cristalloidi" in n:
        d.polygon([(52,402),(150,285),(256,330),(365,275),(462,402)],fill=(120,135,175))
        for i,x in enumerate([125,190,256,325,392]):
            h=120+((i*47)%85)
            d.polygon([(x-30,402),(x,402-h),(x+30,402)],fill=(150,205,255),outline=(95,160,230),width=3)
            d.line([(x,402-h),(x,402)],fill=(225,245,255),width=4)
    elif "nero inina" in n or "neroinina" in n:
        for i,x in enumerate([105,175,245,315,385]):
            house(d,x,402,62,58,wall=(242,234,214),roof=(190,110,95))
        d.ellipse([cx+72,150,cx+168,246],fill=(248,222,190),outline=(190,160,120),width=4)
        d.ellipse([cx+48,132,cx+192,168],fill=(90,130,230))
        d.line([(cx+95,246),(cx+80,330)],fill=(120,95,70),width=13)
    elif "lago di ghiacciavite" in n:
        d.ellipse([70,300,442,422],fill=(165,220,255),outline=(110,180,240),width=5)
        d.ellipse([125,325,390,408],fill=(215,242,255))
        for i,x in enumerate([105,175,256,340,410]):
            d.polygon([(x-24,340),(x,245-(i%2)*35),(x+24,340)],fill=(200,235,255),outline=(130,195,245),width=3)
        sun(d,cx,185,30,(220,242,255))
    elif "fossa aberrante" in n:
        d.ellipse([62,288,450,426],fill=(42,52,110),outline=(95,130,220),width=6)
        d.ellipse([130,318,382,412],fill=(18,24,62))
        for i in range(8):
            a=i*math.pi/4; x=cx+math.cos(a)*150; y=355+math.sin(a)*48
            d.polygon([(x-16,y),(x,y-78),(x+16,y)],fill=(140,185,255),outline=(95,145,230),width=2)
        d.ellipse([cx-24,332,cx+24,378],fill=(120,170,255))
    elif "bomba mentale" in n:
        d.ellipse([cx-105,195,cx+105,395],fill=(120,155,250),outline=(75,110,210),width=5)
        for i in range(9):
            x=cx+math.cos(i*0.85)*72; y=295+math.sin(i*1.9)*62
            d.ellipse([x-30,y-26,x+30,y+26],fill=(155,190,255))
        d.line([(cx,198),(cx+52,142)],fill=(140,110,75),width=9)
        sun(d,cx+66,132,24,(255,205,110))
    elif "golem schizofrenico" in n:
        d.rounded_rectangle([cx-82,240,cx+82,402],22,fill=(150,160,185),outline=(100,112,145),width=5)
        for sx in (-1,1):
            d.ellipse([cx+sx*52-46,142,cx+sx*52+46,238],fill=(175,185,210),outline=(115,128,165),width=4)
            for dx in (-18,18):
                d.ellipse([cx+sx*52+dx-8,182,cx+sx*52+dx+8,198],fill=(70,130,255) if sx<0 else (240,100,90))
            d.line([(cx+sx*82,285),(cx+sx*132,382)],fill=(135,145,175),width=30)
        for i in range(5):
            x=cx-64+i*32; d.polygon([(x-13,248),(x,198),(x+13,248)],fill=(150,205,255))
    elif "drago marino" in n:
        d.ellipse([95,275,405,402],fill=(85,160,230),outline=(55,120,195),width=5)
        d.ellipse([330,195,442,305],fill=(105,185,248),outline=(60,135,210),width=4)
        d.polygon([(420,248),(478,272),(420,298)],fill=(150,215,255))
        d.ellipse([382,228,400,246],fill=(35,60,110))
        for sx in (-1,1):
            d.polygon([(235,285),(150,175),(300,225)],fill=(170,220,255),outline=(110,180,240),width=3)
        for i in range(6):
            x=135+i*42; d.polygon([(x-15,292),(x,238),(x+15,292)],fill=(200,240,255))
        d.ellipse([70,382,445,424],fill=(140,205,250))
    elif "torturatore" in n:
        humanoid(d,215,398,1.12,cloth=(70,95,175),hat=(55,70,140))
        for i in range(7):
            x=330+math.cos(i*0.75)*58; y=235+math.sin(i*0.75)*72
            d.ellipse([x-10,y-10,x+10,y+10],fill=(95,90,105))
        d.line([(285,300),(330,235)],fill=(120,95,70),width=9)
        d.ellipse([105,382,420,424],fill=(140,205,250))
        for i in range(4): flower(d,120+i*82,360,(150,195,255),11)
    elif "simulatore" in n:
        for i,x in enumerate([135,256,377]):
            d.rounded_rectangle([x-52,205+(i%2)*38,x+52,345+(i%2)*38],10,fill=(80,115,205),outline=(50,80,160),width=4)
            d.rectangle([x-42,218+(i%2)*38,x+42,330+(i%2)*38],fill=(185,225,255))
            tree(d,x,330+(i%2)*38,0.42)
        gear(d,cx,392,32)
    elif "inciampare" in n:
        humanoid(d,205,330,1.0,cloth=(110,155,240),hat=(85,125,220))
        d.ellipse([330,352,425,412],fill=(165,162,156),outline=(115,112,106),width=4)
        d.line([(250,350),(345,385)],fill=(105,100,95),width=24)
        for i in range(5): flower(d,330+i*28,215-i*20,(150,200,255),12)
    elif name=="Ripristino creature":
        for i,x in enumerate([130,195,256,320,385]):
            y=330-(i%2)*55
            d.ellipse([x-42,y-70,x+42,y+55],fill=(255,232,160),outline=(235,190,90),width=4)
            d.rectangle([x-8,y-118,x+8,y-66],fill=(90,220,120)); d.rectangle([x-26,y-100,x+26,y-84],fill=(90,220,120))
            d.ellipse([x-18,y-28,x-6,y-14],fill=(80,65,40)); d.ellipse([x+8,y-28,x+20,y-14],fill=(80,65,40))
        d.arc([90,300,422,430],0,180,fill=(255,205,80),width=10)
    elif name=="Ripristino strutture":
        house(d,205,398,215,155,wall=(245,228,195),roof=(190,110,75))
        tower(d,385,398,86,205,wall=(232,222,200),roof=(150,95,70))
        d.line([(300,360),(385,215)],fill=(150,105,65),width=18)
        d.rectangle([352,178,438,222],fill=(165,170,180),outline=(105,110,125),width=4)
        for i,x in enumerate([110,180,320,410]): gear(d,x,392,27)
        sun(d,120,175,30)
    elif name=="Cannibale di pietra":
        d.rounded_rectangle([cx-115,225,cx+115,402],26,fill=(145,142,138),outline=(95,92,88),width=6)
        d.rounded_rectangle([cx-82,128,cx+82,248],22,fill=(165,162,156),outline=(105,102,98),width=5)
        d.rectangle([cx-68,205,cx+68,252],fill=(95,88,84))
        for i in range(6):
            x=cx-58+i*22; d.polygon([(x,208),(x+11,242),(x+22,208)],fill=(252,248,235))
        for dx in (-38,38): d.ellipse([cx+dx-12,160,cx+dx+12,184],fill=(240,80,65))
        for sx in (-1,1):
            d.line([(cx+sx*110,275),(cx+sx*168,382)],fill=(135,132,128),width=42)
            d.ellipse([cx+sx*168-34,352,cx+sx*168+34,420],fill=(155,152,148),outline=(100,98,94),width=4)
        d.ellipse([cx+138,300,cx+198,360],fill=(255,214,90),outline=(205,165,60),width=4)
        for i in range(5):
            x=cx-72+i*36; d.polygon([(x-14,140),(x,92),(x+14,140)],fill=(150,148,144))
    elif name=="Pioggia":
        for cx2 in (150,256,362):
            d.ellipse([cx2-88,150,cx2+88,245],fill=(150,175,220),outline=(105,135,195),width=4)
            d.ellipse([cx2-55,125,cx2+55,205],fill=(175,200,238))
        for i in range(16):
            x=78+i*24; d.line([(x,268),(x-24,372)],fill=(80,150,245),width=7)
            d.ellipse([x-34,368,x-14,396],fill=(120,190,255))
        d.ellipse([80,388,432,428],fill=(150,205,250),outline=(95,165,235),width=4)
        tree(d,105,398,0.72); tree(d,410,398,0.66)
    elif name=="Serenità":
        sun(d,cx,255,72,(255,238,175))
        for i in range(12):
            a=i*math.pi/6
            d.line([(cx+math.cos(a)*88,255+math.sin(a)*88),(cx+math.cos(a)*128,255+math.sin(a)*128)],fill=(255,205,80),width=9)
        for sx in (-1,1):
            d.polygon([(cx+sx*70,285),(cx+sx*205,205),(cx+sx*185,330)],fill=(255,252,242),outline=(230,210,170),width=4)
        for i,x in enumerate([120,190,256,325,395]): flower(d,x,392,[(255,170,200),(255,220,110),(190,220,255)][i%3],13)
    elif name=="Naturalizzare":
        tree(d,cx,402,1.55)
        pine(d,110,402,1.05); pine(d,405,402,0.95)
        for i,x in enumerate([95,160,225,300,365,425]): flower(d,x,398,[(245,140,190),(255,220,90),(170,220,255)][i%3],13)
        for i in range(7):
            x=120+i*45; d.line([(x,360),(x+18,318)],fill=(80,175,95),width=7)
    elif name=="Necrosi":
        d.ellipse([cx-105,175,cx+105,390],fill=(150,55,72),outline=(105,32,48),width=6)
        for i in range(9):
            a=i*math.pi*2/9; x=cx+math.cos(a)*112; y=282+math.sin(a)*92
            d.polygon([(x-16,y),(x+math.cos(a)*58,y+math.sin(a)*58),(x+16,y)],fill=(115,38,55))
        for dx in (-42,42): d.ellipse([cx+dx-14,245,cx+dx+14,273],fill=(45,18,28))
        for i in range(6):
            x=cx-78+i*31; d.line([(x,335),(x-10,412)],fill=(205,70,85),width=9)
        for i,x in enumerate([100,165,350,415]): d.ellipse([x-24,372,x+24,412],fill=(180,80,95))
    elif name=="Igiene mentale":
        d.ellipse([cx-110,180,cx+110,385],fill=(175,205,255),outline=(110,155,235),width=6)
        for i in range(8):
            x=cx+math.cos(i*0.85)*68; y=282+math.sin(i*1.8)*58
            d.ellipse([x-34,y-28,x+34,y+28],fill=(215,235,255))
        for i in range(10):
            x=95+i*36; y=150+(i%3)*24
            d.ellipse([x-17,y-17,x+17,y+17],outline=(150,205,255),width=5)
        d.rectangle([cx+88,315,cx+158,402],fill=(252,250,242),outline=(175,180,195),width=4)
    elif name=="Bisturi di mana":
        d.line([(120,392),(330,215)],fill=(105,118,155),width=26)
        d.polygon([(330,215),(445,128),(398,255)],fill=(205,235,255),outline=(130,180,240),width=5)
        d.ellipse([105,330,205,430],outline=(120,175,250),width=12)
        for i,x in enumerate([105,185,265,345]):
            d.rectangle([x,348,x+58,420],fill=(252,250,242),outline=(175,180,195),width=3)
        sun(d,405,165,26,(190,225,255))
    elif name=="Ansiolitico d'emergenza":
        d.rounded_rectangle([cx-135,190,cx-15,402],20,fill=(245,155,85),outline=(195,110,55),width=6)
        d.rectangle([cx-122,172,cx-28,212],fill=(250,248,240),outline=(190,180,165),width=4)
        d.rectangle([cx-118,258,cx-32,352],fill=(255,252,245))
        d.rectangle([cx-84,278,cx-66,332],fill=(95,170,240)); d.rectangle([cx-102,296,cx-48,314],fill=(95,170,240))
        for i,c in enumerate([(150,205,255),(255,235,175),(185,240,205)]):
            x=cx+62; y=235+i*68
            d.rounded_rectangle([x-58,y-24,x+58,y+24],24,fill=c,outline=(150,160,180),width=4)
            d.line([(x,y-24),(x,y+24)],fill=(255,255,255),width=6)
    elif name=="Elisir abietto":
        d.ellipse([cx-108,232,cx+108,408],fill=(165,95,195),outline=(120,62,150),width=6)
        d.rectangle([cx-34,158,cx+34,248],fill=(145,82,175),outline=(105,55,135),width=5)
        d.rectangle([cx-42,128,cx+42,166],fill=(185,135,90),outline=(140,100,60),width=4)
        d.ellipse([cx-48,292,cx+48,382],fill=(235,105,125),outline=(190,70,90),width=4)
        for dx in (-20,20): d.ellipse([cx+dx-8,322,cx+dx+8,338],fill=(70,25,45))
        for i in range(9):
            x=cx+math.cos(i*0.8)*78; y=300+math.sin(i*1.7)*62
            d.ellipse([x-15,y-15,x+15,y+15],fill=(220,155,245))
        for sx in (-1,1): d.polygon([(cx+sx*92,238),(cx+sx*150,160),(cx+sx*128,262)],fill=(125,70,155))
    elif name=="Testuggine temporale":
        d.ellipse([78,248,435,402],fill=(92,170,140),outline=(58,130,102),width=6)
        d.ellipse([135,205,380,345],fill=(125,200,165),outline=(75,155,120),width=5)
        d.ellipse([190,150,325,285],fill=(252,248,232),outline=(215,178,95),width=8)
        for i in range(12):
            a=i*math.pi/6; x=cx+math.cos(a)*52; y=218+math.sin(a)*52
            d.ellipse([x-6,y-6,x+6,y+6],fill=(90,130,190))
        d.line([(cx,218),(cx+36,192)],fill=(70,75,95),width=7); d.line([(cx,218),(cx-22,252)],fill=(220,90,80),width=7)
        d.ellipse([398,292,468,362],fill=(140,215,175),outline=(80,160,125),width=4)
        d.ellipse([438,314,452,328],fill=(40,70,60))
        for x in (130,350): d.ellipse([x-34,378,x+34,424],fill=(110,190,150),outline=(70,145,110),width=4)
        for sx in (-1,1): d.ellipse([cx+sx*150-42,168,cx+sx*150+42,252],outline=(140,200,255),width=8)
    elif name=="Anziano":
        humanoid(d,cx,402,1.12,cloth=(105,130,205),hat=(80,105,185))
        d.polygon([(cx-38,300),(cx+38,300),(cx,402)],fill=(248,248,245))
        for dx in (-24,24): d.ellipse([cx+dx-20,222,cx+dx+20,258],outline=(80,85,110),width=5)
        d.line([(cx+105,402),(cx+128,205)],fill=(135,95,60),width=13)
        d.ellipse([cx+112,172,cx+146,206],fill=(150,205,255))
        d.rectangle([cx-150,300,cx-82,392],fill=(85,130,235),outline=(55,95,185),width=4)
        d.line([(cx-116,300),(cx-116,392)],fill=(250,245,230),width=5)
    elif name=="Architettare":
        d.polygon([(70,402),(256,405),(442,402),(400,300),(112,300)],fill=(248,240,218),outline=(190,170,135),width=5)
        for i,x in enumerate([130,195,256,320,385]):
            h=105+(i%2)*45; d.line([(x,330),(x,330-h)],fill=(120,150,220),width=8)
        d.line([(105,245),(256,150),(407,245)],fill=(245,205,95),width=12)
        sun(d,cx,150,26,(255,232,150))
        d.line([(390,402),(445,230)],fill=(215,180,100),width=10); d.line([(445,230),(375,190)],fill=(215,180,100),width=10)
        house(d,140,402,105,78,wall=(245,235,210),roof=(150,175,235))
    elif name=="Stregone della solitudine":
        humanoid(d,225,402,1.18,cloth=(62,78,160),hat=(48,62,140))
        d.polygon([(150,205),(300,205),(262,105)],fill=(55,70,150))
        d.ellipse([cx+62,255,cx+112,305],fill=(255,220,120),outline=(205,165,70),width=5)
        d.line([(cx+87,205),(cx+87,255)],fill=(120,95,60),width=8)
        house(d,392,402,128,98,wall=(240,225,195),roof=(105,130,215))
        for i,x in enumerate([95,150,330,430]): flower(d,x,398,(150,200,255),11)
    elif name=="Endocanalizzatore":
        d.ellipse([cx-88,190,cx+88,366],outline=(120,175,250),width=18)
        d.ellipse([cx-52,228,cx+52,332],fill=(95,155,255),outline=(210,238,255),width=5)
        for i in range(6):
            a=i*math.pi/3; x=cx+math.cos(a)*128; y=278+math.sin(a)*128
            d.line([(cx+math.cos(a)*88,278+math.sin(a)*88),(x,y)],fill=(140,195,255),width=9)
            d.ellipse([x-18,y-18,x+18,y+18],fill=(190,228,255),outline=(120,175,250),width=4)
        d.rectangle([cx-78,372,cx+78,408],fill=(105,120,170),outline=(70,85,130),width=4)
        gear(d,118,382,30,(175,195,230))
        d.rectangle([368,330,432,412],fill=(252,250,242),outline=(175,180,195),width=4)
    # --- Sangue/Botanico Leonardo 2026-12-20: motivi propri ---
    elif name=="Fiume di sangue":
        d.rectangle([36,120,476,430],fill=(70,28,34))
        for i in range(15):
            y=140+i*20; x=cx+math.sin(i*0.62)*105
            d.ellipse([x-95,y-24,x+95,y+24],fill=(178,30,40) if i%2 else (205,48,55))
        for i in range(7):
            x=cx-105+i*35
            d.line([(x,262),(x,318)],fill=(245,240,225),width=11)
            d.ellipse([x-10,252,x+10,272],fill=(245,240,225)); d.ellipse([x-10,308,x+10,328],fill=(245,240,225))
        for x,y in [(105,180),(405,215),(120,375),(400,385)]:
            d.polygon([(x-18,y+42),(x,y-38),(x+18,y+42)],fill=(95,40,45))
    elif name=="Caveau sinistro":
        d.rectangle([36,120,476,430],fill=(52,48,68))
        d.rectangle([cx-145,165,cx+145,405],fill=(105,100,125),outline=(70,66,88),width=6)
        d.ellipse([cx-92,195,cx+92,379],fill=(215,170,80),outline=(150,112,48),width=8)
        d.ellipse([cx-58,229,cx+58,345],fill=(185,140,62),outline=(120,88,38),width=5)
        d.ellipse([cx-20,267,cx+20,307],fill=(90,66,34))
        for i in range(6):
            x=cx-125+i*50; d.ellipse([x-13,382,x+13,408],fill=(245,200,85),outline=(190,150,60),width=3)
        d.polygon([(cx,138),(cx-22,182),(cx+22,182)],fill=(205,48,55))
    elif name=="Pianura lancinante":
        d.rectangle([36,300,476,430],fill=(178,105,78))
        for i in range(13):
            x=78+i*30; h=95+(i%4)*34
            d.polygon([(x-13,402),(x,402-h),(x+13,402)],fill=(225,228,235),outline=(150,155,168),width=3)
            d.rectangle([x-24,392,x+24,404],fill=(115,78,52))
        for i in range(7):
            x=90+i*52; d.line([(x,418),(x+38,404)],fill=(205,48,55),width=7)
        sun(d,405,172,30,(255,205,150))
    elif name=="Festa delle baccanti":
        d.rectangle([36,120,476,430],fill=(92,48,105))
        for i in range(7):
            x=88+i*56
            d.line([(x,405),(x+22,205)],fill=(72,130,78),width=9)
            for j in range(6):
                d.ellipse([x+8+((j%2)*22-11)-14,225+j*24-14,x+8+((j%2)*22-11)+14,225+j*24+14],fill=(145,70,195))
        for x in (150,256,362):
            d.line([(x,405),(x,330)],fill=(215,170,85),width=10)
            d.polygon([(x-52,275),(x+52,275),(x,345)],fill=(232,185,90),outline=(170,128,55),width=4)
            d.ellipse([x-44,262,x+44,288],fill=(178,42,72))
        for i,x in enumerate(range(80,450,46)): flower(d,x,165,[(245,140,200),(195,140,245),(255,215,130)][i%3],12)
    elif name=="Landa Laida":
        d.rectangle([36,295,476,430],fill=(105,112,70))
        for i,x in enumerate([110,205,315,410]):
            d.rounded_rectangle([x-36,225+(i%2)*28,x+36,392],18,fill=(158,162,152),outline=(105,110,100),width=5)
            d.line([(x-20,285+(i%2)*28),(x+20,285+(i%2)*28)],fill=(105,110,100),width=6)
            d.ellipse([x-52,382,x+52,420],fill=(115,158,78))
        for x in (160,360):
            d.line([(x,405),(x+18,315)],fill=(158,200,140),width=17)
            for dx in (-24,0,24): d.line([(x+18,315),(x+18+dx,262)],fill=(158,200,140),width=11)
        d.ellipse([cx-38,150,cx+38,226],fill=(232,228,212))
        for dx in (-16,16): d.ellipse([cx+dx-8,178,cx+dx+8,194],fill=(45,48,42))
    elif name=="Campi di fango":
        d.rectangle([36,260,476,430],fill=(128,98,64))
        for x,y,r in [(140,340,82),(285,385,98),(405,325,72),(215,300,58)]:
            d.ellipse([x-r,y-30,x+r,y+30],fill=(148,112,72),outline=(105,78,48),width=4)
            d.ellipse([x-28,y-34,x+28,y+6],fill=(178,140,96))
            d.ellipse([x+18,y-52,x+48,y-24],fill=(190,152,105))
        for i,x in enumerate(range(85,450,58)):
            d.line([(x,300),(x+(18 if i%2 else -14),205)],fill=(132,102,70),width=13)
        d.line([(70,248),(445,225)],fill=(132,102,70),width=10)
        for i,x in enumerate(range(105,430,52)):
            d.ellipse([x-15,398-(i%2)*22,x+15,424-(i%2)*22],fill=(92,68,44))
    elif name=="Boschi di sempricerna":
        d.rectangle([36,120,476,430],fill=(38,92,72))
        for x,s2 in [(105,1.15),(185,0.9),(330,1.0),(415,1.25),(256,1.45)]:
            pine(d,x,408,s2,col=(34,118,72))
        for i,x in enumerate(range(80,450,46)):
            d.ellipse([x-7,205+(i%3)*48,x+7,219+(i%3)*48],fill=(220,255,155))
        flowers(d,rng,14,385)
    elif name=="Muro di carne":
        d.rounded_rectangle([cx-140,165,cx+140,408],26,fill=(210,108,108),outline=(150,64,68),width=7)
        for i in range(7):
            x=cx-120+i*40; d.ellipse([x-24,140,x+24,188],fill=(228,132,128))
        for i in range(6):
            x=cx-88+(i%3)*88; y=235+(i//3)*95
            d.ellipse([x-30,y-30,x+30,y+30],fill=(248,242,230))
            d.ellipse([x-12,y-12,x+12,y+12],fill=(150,32,42))
        for i in range(5):
            x=cx-110+i*55; d.line([(x,398),(x+24,205)],fill=(165,42,52),width=8)
    elif name=="Zombo":
        humanoid(d,cx,405,1.22,cloth=(105,75,95),zombie=True)
        d.rectangle([cx-42,292,cx+42,330],fill=(150,205,140),outline=(95,145,90),width=4)
        for i in range(6):
            x=cx-32+i*13; d.polygon([(x,330),(x+6,356),(x+12,330)],fill=(248,244,230))
        for sx in (-1,1):
            d.line([(cx+sx*58,300),(cx+sx*128,338)],fill=(150,205,140),width=24)
            d.ellipse([cx+sx*128-22,318,cx+sx*128+22,362],fill=(150,205,140))
        d.line([(cx-48,350),(cx+38,398)],fill=(178,42,52),width=11)
    elif name=="Zombie":
        humanoid(d,cx,402,1.0,cloth=(112,112,105),zombie=True)
        d.rectangle([cx-34,300,cx+34,330],fill=(168,184,152),outline=(110,125,100),width=4)
        for sx in (-1,1):
            d.line([(cx+sx*46,305),(cx+sx*105,340)],fill=(168,184,152),width=20)
        d.ellipse([cx-95,385,cx+95,422],fill=(105,112,70))
    elif name=="Spinomostro":
        d.ellipse([cx-150,225,cx+120,405],fill=(88,155,88),outline=(55,115,62),width=6)
        d.ellipse([cx+72,205,cx+205,345],fill=(102,172,96),outline=(60,125,66),width=5)
        d.polygon([(cx+185,285),(cx+255,310),(cx+185,338)],fill=(122,188,108))
        for i in range(6):
            x=cx+178+i*11; d.polygon([(x,332),(x+6,360),(x+12,332)],fill=(248,244,230))
        for i in range(18):
            a=i*2.4; x=cx-20+math.cos(a)*118; y=300+math.sin(i*1.7)*62
            d.polygon([(x-13,y),(x,y-72),(x+13,y)],fill=(198,170,102),outline=(150,122,68),width=3)
        for dx in (-28,28): d.ellipse([cx+128+dx-10,248,cx+128+dx+10,268],fill=(35,60,38))
        for x in (cx-95,cx+55):
            d.rectangle([x-26,382,x+26,425],fill=(78,140,80))
    elif name=="Blob di liane":
        d.ellipse([cx-135,185,cx+135,408],fill=(110,205,115),outline=(62,150,72),width=6)
        for i in range(9):
            a=i*math.pi*2/9; x=cx+math.cos(a)*118; y=300+math.sin(a)*92
            d.line([(x,y),(cx+math.cos(a+0.7)*72,300+math.sin(a+0.7)*72)],fill=(72,150,78),width=13)
            d.ellipse([x-24,y-15,x+24,y+15],fill=(92,190,98))
        d.polygon([(cx,205),(cx-38,330),(cx+38,330)],fill=(155,242,180),outline=(90,200,125),width=5)
        for dx in (-52,52):
            d.ellipse([cx+dx-17,282,cx+dx+17,316],fill=(38,82,45))
            d.ellipse([cx+dx-6,290,cx+dx+8,304],fill=(255,255,255))
    elif name=="Fantasma silvestre":
        d.ellipse([cx-98,175,cx+98,385],fill=(190,245,205),outline=(105,205,140),width=6)
        for i in range(5):
            x=cx-80+i*40; d.ellipse([x-25,345,x+25,408],fill=(190,245,205))
        for sx in (-1,1):
            d.line([(cx+sx*42,195),(cx+sx*105,118)],fill=(115,86,56),width=13)
            d.line([(cx+sx*78,152),(cx+sx*128,138)],fill=(115,86,56),width=9)
            d.ellipse([cx+sx*118-26,100,cx+sx*118+26,132],fill=(115,220,125))
        for dx in (-40,40): d.ellipse([cx+dx-14,248,cx+dx+14,282],fill=(38,105,62))
        d.ellipse([cx-16,305,cx+16,348],fill=(42,112,68))
        for i,x in enumerate(range(95,430,48)): flower(d,x,398,(150,240,170),11)
    elif name=="Fontana della beatitudine":
        d.ellipse([cx-165,330,cx+165,418],fill=(238,234,222),outline=(175,168,148),width=6)
        d.ellipse([cx-140,318,cx+140,392],fill=(140,215,255),outline=(95,175,235),width=5)
        d.rectangle([cx-24,225,cx+24,345],fill=(238,234,222),outline=(175,168,148),width=4)
        d.ellipse([cx-88,198,cx+88,252],fill=(238,234,222),outline=(175,168,148),width=5)
        d.ellipse([cx-66,192,cx+66,236],fill=(165,228,255))
        d.ellipse([cx-30,125,cx+30,185],fill=(175,232,255),outline=(110,195,245),width=4)
        for sx in (-1,1):
            for i in range(4):
                d.arc([cx+sx*30-62,150+i*28,cx+sx*30+62,245+i*28],200 if sx<0 else -20,340 if sx<0 else 160,fill=(140,215,255),width=7)
            d.ellipse([cx+sx*128-30,245,cx+sx*128+30,305],fill=(250,228,200))
            d.ellipse([cx+sx*128-42,215,cx+sx*128+42,245],outline=(245,210,110),width=7)
        for i,x in enumerate(range(95,430,48)): flower(d,x,402,[(255,185,215),(255,230,140),(190,215,255)][i%3],11)
    elif name=="Sacrificio del sangue":
        d.ellipse([cx-130,330,cx+130,412],fill=(140,90,78),outline=(95,60,52),width=6)
        d.polygon([(cx,150),(cx-58,300),(cx+58,300)],fill=(215,48,58),outline=(155,30,42),width=5)
        for i,x in enumerate([cx-125,cx,cx+125]):
            d.ellipse([x-30,245-(i%2)*38,x+30,305-(i%2)*38],fill=(232,78,86))
            d.ellipse([x-12,258-(i%2)*38,x+12,282-(i%2)*38],fill=(255,190,185))
        d.line([(cx-150,385),(cx+150,385)],fill=(120,70,58),width=10)
    elif name=="Vortice del terrore":
        d.rectangle([36,120,476,430],fill=(58,30,48))
        for i in range(5):
            r=150-i*27; y=355-i*46
            d.ellipse([cx-r,y-34,cx+r,y+34],outline=(205,62,72) if i%2 else (165,42,58),width=17)
        d.ellipse([cx-42,128,cx+42,212],fill=(28,16,34),outline=(205,62,72),width=6)
        for i in range(8):
            a=i*math.pi/4; x=cx+math.cos(a)*168; y=300+math.sin(a)*78
            d.polygon([(x-14,y+30),(x,y-38),(x+14,y+30)],fill=(238,232,215))
    elif name=="Rianimare":
        d.rectangle([cx-140,330,cx+140,410],fill=(108,78,60),outline=(72,50,38),width=6)
        d.polygon([(cx-155,338),(cx+155,338),(cx+105,292),(cx-105,292)],fill=(138,102,76),outline=(90,64,44),width=5)
        d.line([(cx-55,335),(cx-115,218)],fill=(158,200,140),width=26)
        for dx in (-34,0,34): d.line([(cx-115,218),(cx-115+dx,158)],fill=(158,200,140),width=15)
        d.ellipse([cx+28,205,cx+118,295],fill=(238,234,218),outline=(175,170,150),width=5)
        for dx in (-22,22): d.ellipse([cx+73+dx-11,238,cx+73+dx+11,260],fill=(48,52,46))
        d.rectangle([cx+52,278,cx+94,300],fill=(210,205,190))
        for i,x in enumerate(range(90,440,58)): d.ellipse([x-16,392,x+16,420],fill=(120,180,105))
    elif name=="Emomagia":
        d.ellipse([cx-92,205,cx+92,395],fill=(215,52,64),outline=(155,32,44),width=6)
        for sx in (-1,1):
            d.ellipse([cx+sx*62-52,158,cx+sx*62+52,262],fill=(228,72,82),outline=(160,36,48),width=5)
            d.line([(cx+sx*55,185),(cx+sx*132,118)],fill=(185,42,54),width=19)
        d.polygon([(cx-52,355),(cx,425),(cx+52,355)],fill=(205,48,60))
        d.ellipse([cx-58,258,cx+58,345],outline=(255,175,175),width=9)
        for i,x in enumerate(range(95,430,54)): d.polygon([(x,150+(i%2)*26),(x-13,185+(i%2)*26),(x+13,185+(i%2)*26)],fill=(232,78,86))
    elif name=="Emorragia":
        d.rectangle([36,120,476,430],fill=(88,34,44))
        for i in range(9):
            x=92+i*42
            d.line([(x,175),(x-26,345)],fill=(215,48,58),width=12)
            d.polygon([(x-42,345),(x-26,405),(x-10,345)],fill=(232,72,82))
        d.ellipse([cx-150,382,cx+150,428],fill=(185,36,48))
        d.ellipse([cx-38,128,cx+38,204],fill=(232,78,86))
    elif name=="Psicoemorragia":
        d.ellipse([cx-165,180,cx-5,385],fill=(215,55,66),outline=(155,35,46),width=6)
        d.ellipse([cx+5,170,cx+170,380],fill=(105,140,250),outline=(66,98,205),width=6)
        for i in range(7):
            a=i*0.95; x=cx+88+math.cos(a)*58; y=275+math.sin(i*1.9)*62
            d.ellipse([x-30,y-24,x+30,y+24],fill=(150,185,255))
        d.line([(cx-8,275),(cx+10,275)],fill=(195,105,200),width=16)
        for i,x in enumerate(range(105,420,62)):
            d.rectangle([x-24,368,x+24,420],fill=(248,246,238),outline=(175,178,190),width=3)
            d.line([(x-14,388),(x+14,388)],fill=(150,155,175),width=4)
    elif name=="Pira di Zusan":
        for i in range(8):
            a=i*math.pi/4; x=cx+math.cos(a)*118
            d.line([(x,405),(cx+math.cos(a+0.5)*42,318)],fill=(115,82,52),width=17)
        d.polygon([(cx,132),(cx-92,365),(cx+92,365)],fill=(255,132,56),outline=(205,88,36),width=5)
        d.polygon([(cx,205),(cx-55,365),(cx+55,365)],fill=(255,185,78))
        d.ellipse([cx-30,108,cx+30,168],fill=(255,218,115))
        d.rectangle([cx+92,300,cx+158,388],fill=(248,240,224),outline=(190,170,135),width=4)
        d.line([(cx+105,330),(cx+145,330)],fill=(165,145,110),width=5)
    elif name=="Paura":
        d.rectangle([36,120,476,430],fill=(48,38,78))
        d.ellipse([cx-105,165,cx+105,395],fill=(58,44,88),outline=(38,30,62),width=6)
        for sx in (-1,1):
            d.ellipse([cx+sx*42-20,232,cx+sx*42+20,272],fill=(248,244,232))
            d.ellipse([cx+sx*42-7,242,cx+sx*42+7,262],fill=(25,20,42))
            d.line([(cx+sx*92,300),(cx+sx*158,368)],fill=(58,44,88),width=26)
        d.ellipse([cx-24,315,cx+24,375],fill=(22,16,38))
        for i in range(6):
            x=cx-105+i*42; d.polygon([(x-16,190),(x,118),(x+16,190)],fill=(76,58,112))
    elif name=="Contratto vampirico":
        d.rectangle([cx-88,175,cx+88,405],fill=(248,242,226),outline=(190,172,140),width=6)
        for i in range(6): d.line([(cx-58,225+i*24),(cx+58,225+i*24)],fill=(150,140,145),width=6)
        d.ellipse([cx+18,338,cx+78,398],fill=(198,38,52))
        for sx in (-1,1):
            d.polygon([(cx+sx*70,215),(cx+sx*205,140),(cx+sx*185,275),(cx+sx*95,300)],fill=(78,48,92),outline=(52,32,66),width=4)
            d.polygon([(cx+sx*34,150),(cx+sx*52,102),(cx+sx*66,152)],fill=(92,58,108))
        d.ellipse([cx-46,132,cx+46,218],fill=(92,58,108))
        for dx in (-18,18): d.ellipse([cx+dx-8,162,cx+dx+8,178],fill=(255,215,120))
        for dx in (-14,14): d.polygon([(cx+dx-7,198),(cx+dx,226),(cx+dx+7,198)],fill=(255,255,255))
    elif name=="Clessidra vegetale":
        d.rectangle([cx-105,148,cx+105,182],fill=(132,98,62),outline=(92,66,40),width=4)
        d.rectangle([cx-105,372,cx+105,406],fill=(132,98,62),outline=(92,66,40),width=4)
        for sx in (-1,1): d.line([(cx+sx*88,182),(cx+sx*88,372)],fill=(115,86,54),width=14)
        d.polygon([(cx-78,185),(cx+78,185),(cx,285)],fill=(205,245,215),outline=(120,200,150),width=5)
        d.polygon([(cx-78,372),(cx+78,372),(cx,285)],fill=(205,245,215),outline=(120,200,150),width=5)
        d.polygon([(cx-48,205),(cx+48,205),(cx,278)],fill=(140,228,140))
        d.ellipse([cx-52,330,cx+52,375],fill=(128,222,132))
        for i,x in enumerate(range(95,430,54)): d.ellipse([x-22,128,x+22,156],fill=(115,220,125))
    elif name=="Crescita disumana":
        d.line([(cx,408),(cx+22,255)],fill=(88,158,88),width=30)
        for i in range(10):
            a=i*math.pi*2/10; x=cx+22+math.cos(a)*105; y=218+math.sin(i*1.8)*48
            d.ellipse([x-42,y-24,x+42,y+24],fill=(115,225,122),outline=(70,175,82),width=3)
        d.ellipse([cx-38,158,cx+82,278],fill=(140,230,140),outline=(85,190,95),width=5)
        for dx in (-24,24): d.ellipse([cx+22+dx-10,205,cx+22+dx+10,225],fill=(42,95,48))
        for sx in (-1,1):
            d.line([(cx+sx*28,320),(cx+sx*145,245)],fill=(95,175,95),width=26)
            d.ellipse([cx+sx*145-30,218,cx+sx*145+30,278],fill=(122,218,128))
        flowers(d,rng,12,390)
    elif name=="Lapide animale":
        d.rounded_rectangle([cx-92,155,cx+92,405],42,fill=(170,174,166),outline=(118,122,114),width=7)
        d.ellipse([cx-42,245,cx+42,330],fill=(128,134,126))
        for i in range(4):
            a=-0.9+i*0.6; x=cx+math.sin(a)*72; y=218-math.cos(a)*18
            d.ellipse([x-20,y-30,x+20,y+30],fill=(128,134,126))
        d.line([(cx-58,368),(cx+58,368)],fill=(118,122,114),width=8)
        for i,x in enumerate(range(88,440,50)): flower(d,x,400,[(255,185,215),(255,230,140),(190,215,255)][i%3],12)
        d.ellipse([cx+62,150,cx+118,188],fill=(115,220,125))
    elif name=="Pietra di Shekara":
        d.ellipse([cx-125,205,cx+125,408],fill=(128,158,122),outline=(88,120,88),width=7)
        for i in range(9):
            a=i*math.pi*2/9; x=cx+math.cos(a)*112; y=300+math.sin(i*2.0)*58
            d.ellipse([x-34,y-19,x+34,y+19],fill=(122,225,130),outline=(78,185,92),width=3)
        d.ellipse([cx-46,140,cx+46,232],fill=(158,255,170),outline=(95,220,125),width=6)
        d.ellipse([cx-18,168,cx+18,204],fill=(240,255,240))
        for sx in (-1,1): d.polygon([(cx+sx*92,300),(cx+sx*128,185),(cx+sx*148,305)],fill=(150,240,165),outline=(95,210,125),width=4)
        flowers(d,rng,12,398)
    elif name=="Taglio viperico":
        for i in range(9):
            a=i*0.72; x=cx+math.cos(a)*105; y=392-i*24
            d.ellipse([x-42,y-34,x+42,y+34],fill=(92,185,98),outline=(58,145,68),width=4)
        d.ellipse([cx+42,128,cx+178,235],fill=(108,205,108),outline=(64,160,74),width=6)
        for sx in (-1,1):
            d.ellipse([cx+122+sx*28-12,158,cx+122+sx*28+12,182],fill=(245,205,78))
            d.polygon([(cx+158,205+sx*18),(cx+172,258+sx*18),(cx+186,205+sx*18)],fill=(250,248,238))
        d.line([(cx+172,195),(cx+232,195)],fill=(232,72,82),width=9)
        d.line([(cx+232,195),(cx+258,172)],fill=(232,72,82),width=8)
        d.line([(cx+232,195),(cx+258,218)],fill=(232,72,82),width=8)
        for i,x in enumerate(range(90,360,54)): flower(d,x,405,(150,240,160),11)
    elif name=="Deformazione innaturale":
        d.ellipse([cx-135,215,cx+105,408],fill=(132,205,122),outline=(88,168,92),width=6)
        d.ellipse([cx+45,145,cx+175,285],fill=(152,220,132),outline=(95,185,100),width=5)
        d.ellipse([cx-175,150,cx-72,262],fill=(118,190,112),outline=(80,155,86),width=5)
        for dx in (-26,26): d.ellipse([cx+110+dx-11,198,cx+110+dx+11,220],fill=(45,105,52))
        d.ellipse([cx-132,192,cx-110,214],fill=(45,105,52))
        for sx in (-1,1):
            d.line([(cx+sx*105,325),(cx+sx*185,395)],fill=(128,200,118),width=30)
            d.ellipse([cx+sx*185-34,368,cx+sx*185+34,425],fill=(148,218,130))
            d.polygon([(cx+110+sx*38,158),(cx+110+sx*58,92),(cx+110+sx*76,162)],fill=(198,170,102))
        for i in range(8):
            a=i*math.pi/4; x=cx-15+math.cos(a)*128; y=300+math.sin(i*1.9)*62
            d.ellipse([x-30,y-17,x+30,y+17],fill=(128,228,134))
    elif name=="Cristallo di mana":
        d.polygon([(cx,125),(cx-62,330),(cx+62,330)],fill=(155,242,180),outline=(90,200,125),width=6)
        for sx in (-1,1):
            d.polygon([(cx+sx*92,205),(cx+sx*135,355),(cx+sx*38,355)],fill=(125,228,155),outline=(80,190,115),width=5)
        d.ellipse([cx-30,225,cx+30,285],fill=(240,255,240))
        d.ellipse([cx-145,365,cx+145,420],fill=(105,185,115))
        for i,x in enumerate(range(95,430,54)): flower(d,x,398,(170,245,185),11)
    elif name=="Lande di cemento":
        d.rectangle([70,300,442,410],fill=(158,158,155),outline=(105,105,102),width=6)
        for i in range(6): d.line([(70+i*62,410),(112+i*62,300)],fill=(110,110,108),width=5)
        for i in range(3): d.line([(70,332+i*28),(442,332+i*28)],fill=(128,128,125),width=4)
        for x,y,w,h in [(105,225,92,82),(285,190,120,118),(205,255,70,55)]:
            d.rectangle([x,y,x+w,y+h],fill=(178,178,174),outline=(112,112,110),width=5)
        d.rectangle([315,225,372,265],fill=(245,205,90))
        for i in range(7): d.line([(85+i*52,285-(i%3)*18),(118+i*52,258-(i%3)*18)],fill=(90,90,88),width=6)
    elif name=="Cittadella d'argento":
        d.rectangle([150,215,362,408],fill=(222,228,238),outline=(150,160,185),width=6)
        for x in (105,365):
            d.rectangle([x,175,x+72,408],fill=(235,240,248),outline=(155,165,190),width=5)
            d.polygon([(x-8,178),(x+36,105),(x+80,178)],fill=(125,140,190))
        d.polygon([(140,218),(256,128),(372,218)],fill=(150,165,205))
        d.ellipse([226,95,286,155],fill=(255,228,140),outline=(220,180,90),width=4)
        d.rectangle([226,305,286,408],fill=(105,120,165))
        for x in (178,318): d.rectangle([x,252,x+28,292],fill=(255,232,150))
    elif name=="Frutteto del tutto":
        for x,sc in [(130,1.0),(256,1.2),(382,1.0)]:
            d.rectangle([x-13,300,x+13,408],fill=(118,82,52))
            d.ellipse([x-82*sc,150,x+82*sc,320],fill=(92,185,98),outline=(58,145,68),width=5)
            for i,c in enumerate([(235,90,85),(255,183,77),(158,102,230),(115,190,255),(255,230,115)]):
                a=i*1.26; fx=x+math.cos(a)*52*sc; fy=235+math.sin(a)*48*sc
                d.ellipse([fx-17,fy-17,fx+17,fy+17],fill=c,outline=(255,255,255),width=3)
    elif name=="Piedistallo promateriale":
        d.rectangle([176,330,336,405],fill=(205,200,190),outline=(145,140,130),width=5)
        d.rectangle([211,205,301,335],fill=(222,218,208),outline=(150,145,135),width=5)
        d.rectangle([161,165,351,210],fill=(238,234,224),outline=(155,150,140),width=5)
        for i,c in enumerate([(235,90,95),(255,217,102),(190,140,95),(115,190,255),(130,230,140)]):
            x=176+i*40; d.polygon([(x,145),(x-20,105),(x+20,105)],fill=c,outline=(255,255,255),width=3)
            d.line([(x,150),(256,185)],fill=c,width=4)
    elif name=="Accumulatore":
        d.rectangle([166,175,346,408],fill=(108,118,140),outline=(70,78,98),width=6)
        for i in range(3):
            x=202+i*54; d.rectangle([x-16,118,x+16,180],fill=(255,210,102),outline=(205,165,60),width=4)
        for i in range(4):
            x=211+(i%2)*90; y=238+(i//2)*82
            d.ellipse([x-27,y-27,x+27,y+27],fill=(158,230,255),outline=(255,255,255),width=4)
        d.line([(190,390),(256,300),(322,390)],fill=(255,235,160),width=8)
    elif name=="Banca della memoria":
        d.rectangle([126,190,386,408],fill=(108,128,210),outline=(70,90,165),width=6)
        d.polygon([(106,195),(256,105),(406,195)],fill=(140,165,235))
        for x in (165,238,311): d.rectangle([x,232,x+36,350],fill=(232,238,250))
        for i in range(3): d.ellipse([181+i*73,142,217+i*73,178],fill=(255,225,128),outline=(220,180,90),width=3)
        d.ellipse([216,300,296,380],fill=(180,210,255),outline=(255,255,255),width=5)
        d.ellipse([241,325,271,355],fill=(80,105,185))
    elif name=="Gigante severo":
        d.rectangle([176,205,336,408],fill=(132,138,148),outline=(88,94,105),width=6)
        d.ellipse([201,92,311,205],fill=(225,183,148),outline=(180,140,108),width=5)
        d.rectangle([186,78,326,112],fill=(76,82,96))
        for sx in (-1,1):
            d.line([(256+sx*78,235),(256+sx*150,385)],fill=(122,128,140),width=42)
            d.ellipse([256+sx*150-32,355,256+sx*150+32,418],fill=(225,183,148))
            d.ellipse([256+sx*34-9,142,256+sx*34+9,160],fill=(35,40,55))
        d.line([(226,182),(286,182)],fill=(120,82,62),width=7)
    elif name=="Macinatore":
        d.polygon([(146,150),(366,150),(296,270),(216,270)],fill=(168,152,140),outline=(115,100,90),width=6)
        d.rectangle([151,270,361,408],fill=(128,112,102),outline=(88,76,68),width=6)
        d.ellipse([186,292,326,402],fill=(190,182,172),outline=(110,100,92),width=6)
        for i in range(8):
            a=i*math.pi/4; d.line([(256,347),(256+math.cos(a)*58,347+math.sin(a)*46)],fill=(105,95,88),width=9)
        for i in range(5):
            x=105+i*58; d.rectangle([x,378,x+38,420],fill=(250,248,240),outline=(175,178,190),width=3)
        d.line([(365,205),(425,300)],fill=(140,108,76),width=13)
    elif name=="Soldato di pietra":
        d.rectangle([191,215,321,408],fill=(158,158,155),outline=(108,108,105),width=6)
        d.ellipse([206,112,306,218],fill=(178,178,174),outline=(118,118,115),width=5)
        d.polygon([(196,128),(256,62),(316,128)],fill=(132,138,148))
        d.rectangle([96,220,176,395],fill=(198,205,214),outline=(140,148,162),width=6)
        d.ellipse([116,278,156,318],fill=(158,218,255))
        d.line([(365,408),(365,150)],fill=(140,108,76),width=11)
        d.polygon([(365,92),(338,155),(392,155)],fill=(225,230,238))
        for sx in (-1,1): d.ellipse([256+sx*28-8,158,256+sx*28+8,174],fill=(90,150,220))
    elif name=="Porta sul futuro":
        d.rectangle([156,105,202,408],fill=(108,128,218)); d.rectangle([310,105,356,408],fill=(108,128,218))
        d.rectangle([136,78,376,122],fill=(128,148,242))
        d.rectangle([202,122,310,408],fill=(158,218,255),outline=(235,248,255),width=5)
        for i in range(5): d.line([(218,385-i*52),(294,340-i*52)],fill=(255,255,255),width=6)
        d.ellipse([282,252,310,280],fill=(255,225,128))
        for i in range(7):
            x=105+i*52; d.ellipse([x,140+(i%3)*62,x+18,158+(i%3)*62],fill=(255,240,180))
    elif name=="Ragno delle fogne":
        d.ellipse([146,235,366,392],fill=(72,62,82),outline=(45,38,55),width=6)
        d.ellipse([196,178,316,292],fill=(92,80,102),outline=(55,46,66),width=5)
        for sx in (-1,1):
            for i in range(4):
                d.line([(256+sx*95,285+i*22),(256+sx*185,395-i*12)],fill=(60,50,70),width=15)
            d.polygon([(256+sx*30,282),(256+sx*12,338),(256+sx*52,300)],fill=(245,240,222))
            for i in range(3): d.ellipse([256+sx*34-10,205+i*24,256+sx*34+10,225+i*24],fill=(242,102,97))
        d.ellipse([116,388,396,425],fill=(108,140,122))
    elif name=="Becchino Benson":
        d.rectangle([196,215,316,408],fill=(62,56,78),outline=(38,34,50),width=6)
        d.ellipse([206,112,306,220],fill=(230,215,184),outline=(185,168,138),width=5)
        d.rectangle([216,58,296,122],fill=(42,40,56)); d.ellipse([176,108,336,140],fill=(42,40,56))
        for sx in (-1,1): d.ellipse([256+sx*28-8,158,256+sx*28+8,174],fill=(218,76,82))
        d.line([(365,408),(365,205)],fill=(140,108,76),width=12)
        d.polygon([(330,408),(400,408),(385,330),(345,330)],fill=(184,189,198))
        d.rectangle([92,250,162,408],fill=(158,163,172),outline=(112,118,128),width=5)
        d.arc([92,218,162,282],180,360,fill=(158,163,172),width=34)
    elif name=="Cubo d'erba":
        d.rectangle([136,190,376,408],fill=(108,198,108),outline=(68,155,72),width=7)
        for i in range(12):
            x=156+i*19; d.polygon([(x,198),(x+10,118+(i%4)*18),(x+22,198)],fill=(140,230,128))
        for i in range(6):
            x=166+i*36; y=255+(i%2)*72; d.ellipse([x-20,y-20,x+20,y+20],fill=(184,242,153),outline=(255,255,255),width=3)
        d.line([(136,300),(376,300)],fill=(88,175,88),width=7)
    elif name=="Grande tundra piangente":
        d.rectangle([66,318,446,412],fill=(158,205,190),outline=(105,160,150),width=5)
        for x,y,r in [(140,360,72),(300,382,92),(410,352,58)]:
            d.ellipse([x-r,y-24,x+r,y+24],fill=(115,184,242),outline=(220,245,255),width=4)
        for i in range(9):
            x=92+i*42; d.line([(x,330),(x+16,245-(i%3)*24)],fill=(108,158,128),width=8)
            d.ellipse([x+2,218-(i%3)*24,x+32,252-(i%3)*24],fill=(158,218,255))
        for i in range(16):
            x=82+i*24; d.line([(x,120+(i%4)*28),(x-12,158+(i%4)*28)],fill=(140,200,255),width=5)
    elif name=="Mecenate erbivoro":
        d.rectangle([196,222,316,408],fill=(82,158,92),outline=(55,120,62),width=6)
        d.ellipse([206,112,306,222],fill=(235,189,148),outline=(190,148,112),width=5)
        for i in range(7):
            a=i*0.9; x=256+math.cos(a)*52; y=112+math.sin(a)*24
            d.ellipse([x-24,y-18,x+24,y+18],fill=(108,200,108))
        d.ellipse([330,282,442,340],fill=(242,209,115),outline=(205,170,75),width=5)
        for i in range(4):
            x=352+(i%2)*42; y=292+(i//2)*24; d.ellipse([x-16,y-14,x+16,y+14],fill=(140,218,115))
        d.line([(205,270),(128,345)],fill=(235,189,148),width=24)
        d.ellipse([92,322,152,382],fill=(255,183,77))
    elif name=="Malumaca":
        d.ellipse([96,205,316,398],fill=(158,128,92),outline=(115,90,62),width=6)
        for r in (82,58,34): d.ellipse([206-r,302-r,206+r,302+r],outline=(198,158,102),width=11)
        d.ellipse([246,300,436,398],fill=(184,225,140),outline=(130,185,98),width=5)
        for sx in (-1,1):
            d.line([(385+sx*24,315),(405+sx*38,218)],fill=(184,225,140),width=13)
            d.ellipse([388+sx*38,188,422+sx*38,222],fill=(255,240,160),outline=(220,200,105),width=3)
        d.arc([360,330,425,382],15,150,fill=(95,140,72),width=6)
    elif name=="Fauno performativo":
        d.rectangle([201,218,311,352],fill=(184,128,92),outline=(140,95,65),width=5)
        d.ellipse([206,108,306,218],fill=(235,189,148),outline=(190,148,112),width=5)
        for sx in (-1,1):
            d.polygon([(256+sx*42,122),(256+sx*105,52),(256+sx*78,150)],fill=(225,205,158),outline=(185,165,120),width=4)
            d.line([(256+sx*38,345),(256+sx*58,410)],fill=(140,102,76),width=30)
            d.rectangle([256+sx*58-24,398,256+sx*58+28,422],fill=(76,62,52))
            d.line([(256+sx*52,262),(256+sx*132,322)],fill=(235,189,148),width=24)
        d.ellipse([348,282,442,376],outline=(242,209,115),width=13)
        for i in range(6):
            a=i*1.05; x=256+math.cos(a)*54; y=108+math.sin(a)*22
            d.ellipse([x-22,y-16,x+22,y+16],fill=(128,218,122))
    elif name=="Richiamo della natura":
        for i in range(9):
            a=i*math.pi*2/9; x=256+math.cos(a)*118; y=275+math.sin(a)*92
            d.polygon([(x,y-58),(x-30,y+42),(x+30,y+42)],fill=(115,218,122),outline=(72,175,82),width=4)
        d.ellipse([196,205,316,325],fill=(184,250,158),outline=(255,255,255),width=6)
        d.ellipse([231,230,281,280],fill=(240,255,235))
        for i in range(8):
            x=96+i*46; d.line([(x,392),(x+18,338-(i%3)*22)],fill=(92,185,98),width=9)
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
    ids=identity(c)
    cols=[EL[k] for k in ids]
    img=Image.new("RGB",(W,H),cols[0]); d=ImageDraw.Draw(img)
    # Sfondo/cornice per identita' di mana: tinta unica per un elemento,
    # gradiente multicolore coerente per le miste, neutro per le generiche.
    for y in range(H):
        t=y/(H-1)
        if len(cols)==1:
            col=_mix(_mix(cols[0],(255,252,240),0.20),_mix(cols[0],(20,14,8),0.16),t)
        else:
            pos=t*(len(cols)-1); i=min(int(pos),len(cols)-2)
            col=_mix(cols[i],cols[i+1],pos-i)
            col=_mix(col,(255,252,240),0.10*(1-t))
        d.line([(0,y),(W,y)],fill=col)
    # fascia laterale: segmenti dei colori identita'
    seg=H//len(ids)
    for i,k in enumerate(ids):
        y1=(i+1)*seg if i<len(ids)-1 else H
        d.rectangle([0,i*seg,16,y1],fill=EL[k],outline=(30,24,18),width=2)
    d.rectangle([16,0,W-1,H-1],outline=(22,20,18),width=7)
    avg=tuple(sum(col[i] for col in cols)//len(cols) for i in range(3))
    banner=_mix(avg,(252,246,230),0.80)
    box=_mix(avg,(252,248,236),0.90)
    ink=(38,32,26)
    assert _contrast(ink,banner)>7 and _contrast(ink,box)>7, (c["name"],banner,box)
    d.rounded_rectangle([52,22,460,84],14,fill=banner,outline=_mix(avg,(30,24,18),0.45),width=3)
    for x in (52,460):
        d.ellipse([x-13,40,x+13,66],fill=_mix(avg,(255,255,255),0.35),outline=(60,50,40),width=2)
    f=fit_font(c["name"],372,34)
    tw=d.textlength(c["name"],font=f)
    d.text(((W-tw)/2+8,53),c["name"],font=f,fill=ink,anchor="lm")
    for i,k in enumerate(ids):
        d.pieslice([462,18,502,58],-90+i*360/len(ids),-90+(i+1)*360/len(ids),fill=EL[k])
    d.ellipse([462,18,502,58],outline=(60,50,40),width=3)
    sf=ImageFont.truetype(SERIF,17)
    sym_ink=(40,32,20) if ids[0]=="Luce" else (255,255,255)
    d.text((482,38),SYM[ids[0]][0],font=sf,fill=sym_ink,anchor="mm",
           stroke_width=2,stroke_fill=(40,32,24))
    # illustrazione unica (invariata, ritagliata nella sua finestra:
    # niente sbordature del motivo sulla cornice colorata)
    illus_path=os.path.join(ROOT,"assets/illustrazioni",slug(c["name"])+".webp")
    if os.path.exists(illus_path):
        # illustrazione vera favola piatta (fogli 3x3 ritagliati): cover-crop
        # nella finestra, soggetto in alto
        src=Image.open(illus_path).convert("RGB")
        tw,th=440,310; scale=max(tw/src.width,th/src.height)
        src=src.resize((round(src.width*scale),round(src.height*scale)))
        x=(src.width-tw)//2; y=max(0,(src.height-th)//3)
        img.paste(src.crop((x,y,x+tw,y+th)),(36,120))
    else:
        rng=random.Random(c["name"])
        illus=Image.new("RGB",(W,H),(255,255,255))
        motif(ImageDraw.Draw(illus),c["name"],rng)
        img.paste(illus.crop((36,120,476,430)),(36,120))
    d=ImageDraw.Draw(img)
    d.rectangle([36,120,476,430],outline=(70,58,44),width=4)
    tf=ImageFont.truetype(SERIF_R,25)
    type_ink=(46,34,16) if ids==["Luce"] else (255,252,244)
    d.text((44,448),c["kind"]+(" \u00b7 %d slot Struttura"%c["slots"] if c["kind"]=="Terreno" else ""),
           font=tf,fill=type_ink,stroke_width=0 if ids==["Luce"] else 2,stroke_fill=(30,24,18))
    x=468
    pips=[]
    src=c["prod"] if c["kind"]=="Terreno" else c["cost"]
    for k,v in src.items(): pips += [k]*v
    for k in reversed(pips):
        d.ellipse([x-26,446,x,472],fill=EL[k] if k!="Generico" else (232,230,224),outline=(40,34,28),width=3)
        x-=32
    d.rounded_rectangle([40,486,472,676],10,fill=box,outline=(35,32,28),width=5)
    size=23
    while size>11:
        bf=ImageFont.truetype(SERIF_R,size)
        lines=wrap(d,c["text"],bf,396)
        if len(lines)*(size+7)<=178: break
        size-=1
    bf=ImageFont.truetype(SERIF_R,size)
    lines=wrap(d,c["text"],bf,396)
    assert len(lines)*(size+7)<=186, (c["name"],len(lines),size)
    y=500
    for ln in lines:
        tw=d.textlength(ln,font=bf)
        d.text(((W-tw)/2+8,y),ln,font=bf,fill=(52,46,38))
        y+=size+7
    if c["kind"]=="Creatura":
        for i,val in enumerate([c["atk"],c["hp"]]):
            x0=40+i*54
            d.rectangle([x0,640,x0+48,688],fill=(22,20,18))
            d.text((x0+24,664),str(val),font=ImageFont.truetype(SERIF,30),fill=(255,255,255),anchor="mm")
    return img

TOKENS=[
    dict(name="Zombie",kind="Creatura",cost={"Sangue":0},text="Token Zombie 1/1.",atk=1,hp=1,prod={},slots=0),
    dict(name="Cristallo di mana",kind="Magia reliquia",cost={"Botanico":0},
         text="Token reliquia. Attivata — Sacrifica questo token: aggiungi 1 mana di un elemento a tua scelta.",
         atk=0,hp=0,prod={},slots=0),
    dict(name="Bolla di sangue",kind="Magia oggetto",cost={"Sangue":0},
         text="Token oggetto. Attivata (in qualunque momento) — Sacrifica questo token: infliggi 3 danni a un bersaglio a scelta tra una creatura e un giocatore. Non occupa slot Struttura e non può essere attaccato.",
         atk=0,hp=0,prod={},slots=0),
]

def main():
    cards=parse_cards()
    assert len(cards)==197, len(cards)
    out=os.path.join(ROOT,"assets/cards"); os.makedirs(out,exist_ok=True)
    import sys
    only=set(sys.argv[1:])
    seen={}
    for c in cards:
        if only and c["name"] not in only and slug(c["name"]) not in only: continue
        img=make_card(c)
        path=os.path.join(out,slug(c["name"])+".png")
        img.save(path)
        seen[c["name"]]=path
    for c in TOKENS:
        if only and c["name"] not in only and slug(c["name"]) not in only: continue
        img=make_card(c)
        path=os.path.join(out,slug(c["name"])+".png")
        img.save(path)
        seen[c["name"]]=path
    # audit duplicati: nomi, slug, file e illustrazioni tutti unici
    import hashlib
    names=[c["name"] for c in cards]; slugs=[slug(n) for n in names]
    assert len(set(names))==len(names)==197 and len(set(slugs))==197
    if not only:
        hashes={}; illus={}
        for c in cards+TOKENS:
            path=os.path.join(out,slug(c["name"])+".png")
            hashes[c["name"]]=hashlib.sha256(open(path,"rb").read()).hexdigest()
            im=Image.open(path).crop((37,121,476,430))
            illus[c["name"]]=hashlib.sha256(im.tobytes()).hexdigest()
        assert len(set(hashes.values()))==200, "facce duplicate (197 pool + 3 token)"
        assert len(set(illus.values()))==200, "illustrazioni duplicate (197 pool + 3 token)"
        extra=sorted(f for f in os.listdir(out) if f.endswith(".png") and f[:-4] not in set(slugs)|{slug(c["name"]) for c in TOKENS})
        assert not extra, ("png extra senza carta",extra)
        from collections import Counter
        print("palette audit:",dict(Counter("+".join(identity(c)) for c in cards)))
        print("audit duplicati OK: 197 nomi/slug pool + 3 token, 200 facce/illustrazioni uniche, nessuna png extra")
    print("generated",len(seen),"unique faces")


if __name__=="__main__":
    main()
