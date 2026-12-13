"""Kontrakan Setengah Harga — tes siluet horizontal Jejak Mistis. Tanpa teks/caption."""
import math
import numpy as np
from silueta_studio import R, addglow, ave, brasas, cena, disco, fg, fin, haze, pessoa, push, sky, softblob, terr

INK=(5,5,9); WALL=(13,16,27); WALL2=(20,25,40); FLOOR=(8,9,15)
RIM=(165,190,245); WARM=(255,178,92); PALE=(205,225,255); TEAL=(120,225,210)

def stars(f,t,n=90,seed=4):
    rr=np.random.default_rng(seed)
    for _ in range(n):
        x,y,ph=rr.uniform(0,1920),rr.uniform(25,540),rr.uniform(0,6.3)
        addglow(f,x,y,rr.uniform(1.0,2.2),(210,225,255),.75+.45*math.sin(t*2+ph))

def tree(f,x,y,s=1.0,seed=5):
    r=R(f,x-180*s,y-460*s,x+180*s,y+30*s)
    if not r.ok:return
    rr=np.random.default_rng(seed)
    r.line([(x,y),(x+10*s,y-230*s)],INK,18*s)
    for i in range(7):
        a=rr.uniform(-2.55,-.55); L=rr.uniform(95,185)*s; bx,by=x+10*s,y-rr.uniform(140,220)*s
        ex,ey=bx+L*math.cos(a),by+L*math.sin(a)
        r.line([(bx,by),((bx+ex)/2,(by+ey)/2-15*s),(ex,ey)],INK,6.5*s)
        r.line([(ex,ey),(ex+38*s*math.cos(a-.45),ey+38*s*math.sin(a-.45))],INK,3.2*s)

def unit(f,x,y,w=430,h=330,lit=0.0,t=0.0,door_open=0.0):
    """Satu unit kontrakan: dinding, atap miring, pintu, jendela."""
    r=R(f,x-40,y-h-130,x+w+40,y+25)
    if not r.ok:return
    m=r.poly([(x,y),(x,y-h),(x+w,y-h),(x+w,y)],(10,12,20))
    r.poly([(x-35,y-h+8),(x+w*.52,y-h-105),(x+w+35,y-h+8)],INK)
    r.rim(m,RIM,.38,5)
    # jendela kiri
    wx,wy=x+w*.27,y-h*.58
    if lit>.02:
        fl=lit*(.84+.16*math.sin(t*19)*math.sin(t*6.7))
        addglow(f,wx,wy,105,WARM,.5*fl)
        r.poly([(wx-42,wy-58),(wx+42,wy-58),(wx+42,wy+58),(wx-42,wy+58)],(255,205,130),min(1,fl))
        r.line([(wx,wy-58),(wx,wy+58)],INK,6); r.line([(wx-42,wy),(wx+42,wy)],INK,6)
    else:
        r.poly([(wx-42,wy-58),(wx+42,wy-58),(wx+42,wy+58),(wx-42,wy+58)],(24,31,50))
        r.line([(wx,wy-58),(wx,wy+58)],INK,6); r.line([(wx-42,wy),(wx+42,wy)],INK,6)
    # pintu kanan; celah cahaya bila terbuka
    dx=x+w*.68; dw=92; dh=235
    r.poly([(dx,y),(dx,y-dh),(dx+dw,y-dh),(dx+dw,y)],(2,2,5))
    if door_open>.01:
        gap=dw*min(1,door_open)
        addglow(f,dx+gap/2,y-dh/2,80,WARM,.35*door_open)
        r.poly([(dx,y),(dx,y-dh),(dx+gap,y-dh),(dx+gap,y)],(255,190,110),.75*door_open)
        r.poly([(dx+gap,y),(dx+gap,y-dh),(dx+dw,y-dh+18),(dx+dw,y)],INK)

def row(f,y=900,lit_idx=-1,t=0.0,door_idx=-1,door_open=0.0):
    for i,x in enumerate([70,520,970,1420]):
        unit(f,x,y,410,315,lit=1.0 if i==lit_idx else 0.0,t=t,
             door_open=door_open if i==door_idx else 0.0)

def exterior(f,t,lit_idx=-1,door_idx=-1,door_open=0.0,moon=(1580,235,130)):
    sky(f,"kontrakan_malam",[(0,(4,6,18)),(.55,(16,24,50)),(.8,(40,50,82)),(1,(7,9,17))])
    stars(f,t,95,7)
    disco(f,moon[0],moon[1],moon[2],col=(233,239,251),k=1.0)
    terr(f,push(0,0,1,ay=800),.35,3,650,52,(31,39,63),freq=.8)
    terr(f,push(0,0,1,ay=800),.7,7,775,30,(14,18,31),freq=1.1)
    row(f,905,lit_idx,t,door_idx,door_open)
    tree(f,1850,910,1.0,9); tree(f,45,915,.8,12)
    haze(f,760,90,(145,168,214),.30)
    terr(f,push(0,0,1,ay=800),1.0,11,930,22,(6,7,12),freq=1.4)

def interior(f,t,warm=0.0):
    sky(f,"interior",[(0,(7,9,18)),(.65,(15,19,34)),(1,(5,6,11))])
    r=R(f,0,0,1920,1080)
    r.poly([(0,820),(1920,820),(1920,1080),(0,1080)],FLOOR)
    for x in range(-200,2100,260): r.line([(x,1080),(x+520,820)],(18,22,36),4)
    r.line([(0,820),(1920,820)],(38,46,70),5)
    if warm>.01: addglow(f,1420,360,420,WARM,.20*warm)
    brasas(f,t,n=12,seed=21,col=(180,198,235),k=.30,y0=180,y1=900,vx=12)

def bathroom_door(f,x=1280,y=900,w=300,h=560,open_k=0.0,light=0.0,t=0.0):
    r=R(f,x-90,y-h-90,x+w+160,y+30)
    if not r.ok:return
    r.poly([(x-28,y),(x-28,y-h-28),(x+w+28,y-h-28),(x+w+28,y)],(28,34,54))
    r.poly([(x,y),(x,y-h),(x+w,y-h),(x+w,y)],(3,4,8))
    if light>.01:
        fl=light*(.85+.15*math.sin(t*23)*math.sin(t*7.1))
        addglow(f,x+w/2,y-h/2,260,(190,225,255),.38*fl)
        r.poly([(x,y),(x,y-h),(x+w,y-h),(x+w,y)],(150,190,225),.30*fl)
    if open_k>.01:
        gap=w*min(1,open_k)
        addglow(f,x+gap/2,y-h/2,230,(185,225,255),.45*open_k)
        r.poly([(x,y),(x,y-h),(x+gap,y-h),(x+gap,y)],(165,205,235),.55*open_k)
        # daun pintu miring membuka ke kanan
        r.poly([(x+gap,y),(x+gap,y-h),(x+w+95,y-h+55),(x+w+95,y)],INK)
        r.ell(x+gap+28,y-h*.48,9,9,(190,205,230),.9)
    else:
        r.line([(x+24,y-24),(x+24,y-h+24),(x+w-24,y-h+24),(x+w-24,y-24),(x+24,y-24)],(35,43,66),6)
        r.ell(x+w-48,y-h*.48,10,10,(150,168,205),.85)

def shower(f,x=1430,y=330,on=1.0,t=0.0):
    r=R(f,x-260,y-80,x+300,y+620)
    if not r.ok:return
    r.line([(x,y+430),(x,y),(x+150,y)],(120,140,175),13)
    r.poly([(x+112,y+8),(x+190,y+8),(x+168,y+48),(x+134,y+48)],(95,115,150))
    if on>.01:
        for i in range(26):
            xx=x+122+(i%9)*8+math.sin(t*17+i)*3
            yy=y+62+((i*67+t*620)%430)
            r.line([(xx,yy),(xx-5,yy+42)],(175,220,245),3.2,.55*on)
        softblob(f,x+150,y+500,190,(175,210,235),.20*on)
        haze(f,y+430,95,(165,200,230),.20*on)

def bed(f,x=250,y=925,s=1.0):
    r=R(f,x-60,y-300*s,x+760*s,y+40)
    if not r.ok:return
    r.poly([(x,y-55*s),(x,y-285*s),(x+70*s,y-285*s),(x+70*s,y-55*s)],INK)       # sandaran
    r.poly([(x,y-55*s),(x+690*s,y-55*s),(x+690*s,y),(x,y)],INK)                 # rangka
    r.poly([(x+35*s,y-105*s),(x+675*s,y-105*s),(x+690*s,y-55*s),(x,y-55*s)],(24,30,48)) # kasur
    r.poly([(x+80*s,y-145*s),(x+285*s,y-145*s),(x+300*s,y-105*s),(x+65*s,y-105*s)],(52,64,92)) # bantal
    r.poly([(x+330*s,y-118*s),(x+650*s,y-118*s),(x+675*s,y-55*s),(x+330*s,y-55*s)],(16,20,34)) # selimut

def bag(f,x,y,s=1.0,open_k=0.0):
    r=R(f,x-150*s,y-220*s,x+170*s,y+30)
    if not r.ok:return
    r.poly([(x-105*s,y),(x-88*s,y-128*s),(x+88*s,y-128*s),(x+105*s,y)],INK)
    r.line([(x-48*s,y-128*s),(x-30*s,y-185*s),(x+34*s,y-185*s),(x+50*s,y-128*s)],INK,11*s)
    if open_k>.05:
        r.poly([(x-88*s,y-128*s),(x-150*s,y-205*s*open_k),(x-10*s,y-150*s)],(22,28,44))
        r.poly([(x+88*s,y-128*s),(x+150*s,y-205*s*open_k),(x+10*s,y-150*s)],(22,28,44))
    r.line([(x-88*s,y-70*s),(x+88*s,y-70*s)],(70,88,125),5*s)

def footprints(f,t,n=7):
    # dari pintu kamar mandi (kanan) menuju tempat tidur (kiri), muncul bertahap
    for i in range(n):
        u=i/(n-1); x=1240-u*620; y=955-u*38+((i%2)*34-17)
        a=max(0.0,min(1.0,(t-i*.75)/1.2))
        if a<=0:continue
        addglow(f,x,y,58,TEAL,.42*a)
        r=R(f,x-70,y-55,x+70,y+55)
        if r.ok:
            r.ell(x,y,34,15,(150,240,225),.72*a)
            for j in range(4): r.ell(x-30+j*17,y-24-((j%2)*5),7,6,(170,248,232),.75*a)

def lamp(f,x=1420,y=250,on=1.0,t=0.0):
    r=R(f,x-180,y-80,x+180,y+260)
    if not r.ok:return
    r.line([(x,y-90),(x,y)],INK,8)
    if on>.02:
        fl=on*(.82+.18*math.sin(t*31)*math.sin(t*9.3))
        addglow(f,x,y+35,230,WARM,.62*fl)
        r.ell(x,y+35,34,44,(255,220,155),min(1,fl))
    else:
        r.ell(x,y+35,34,44,(45,52,72),.9)

@cena("S01",cap=None,prova=.55,escala="hook kontrakan")
def s01(f,tl,d,c):
    exterior(f,tl,lit_idx=1,door_idx=1,door_open=.08+.05*math.sin(tl*1.4))
    pessoa(f,1120,938,1.22,walk=0,marcha=0,facing=-1,rimcol=RIM,rimk=1.0)
    brasas(f,tl,n=15,seed=3,col=(190,205,240),k=.42,y0=300,y1=980,vx=20)
    fg(f,push(tl,.04,.4,pan=6,ay=800),13,y=1048,blades=10,rimcol=(140,165,225))
    fin(f,bloom=.42)

@cena("S02",cap=None,prova=.55,escala="pulang shift malam")
def s02(f,tl,d,c):
    exterior(f,tl+8,lit_idx=2,moon=(360,225,112))
    # tiang lampu jalan
    r=R(f,250,180,430,940); r.line([(330,925),(330,300),(430,300)],INK,13)
    addglow(f,445,330,150,WARM,.55); r.ell(445,330,24,30,(255,218,150),.95)
    px=180+tl*118
    pessoa(f,px,945,1.24,walk=tl*3.4,marcha=1.0,rimcol=WARM,rimk=.85)
    bag(f,px-72,940,.62)
    for i in range(3): ave(f,1250+tl*70+i*80,300+24*math.sin(tl+i),1.1,tl*8+i)
    fg(f,push(tl,.05,.35,pan=8,ay=800),17,y=1050,blades=11,rimcol=(140,165,225))
    fin(f,bloom=.4)

@cena("S03",cap=None,prova=.6,escala="lampu menyala sendiri")
def s03(f,tl,d,c):
    interior(f,tl,warm=.25)
    bed(f,180,930,1.0)
    bathroom_door(f,1330,905,285,560,light=0.0,t=tl)
    # lampu mati -> berkedip -> menyala sendiri (sekitar "Hari kedua")
    on=0.0 if tl<2.7 else (0.35+0.65*abs(math.sin(tl*13)) if tl<3.6 else 1.0)
    lamp(f,1470,255,on,tl)
    pessoa(f,760,940,1.18,walk=0,marcha=0,facing=1,rimcol=WARM,rimk=.75)
    fin(f,bloom=.42)

@cena("S04",cap=None,prova=.6,escala="shower tengah malam")
def s04(f,tl,d,c):
    interior(f,tl,warm=.12)
    # dinding ubin kamar mandi kanan
    r=R(f,1050,90,1920,850)
    r.poly([(1050,90),(1920,90),(1920,850),(1050,850)],(12,22,34))
    for x in range(1050,1921,145): r.line([(x,90),(x,850)],(24,40,58),4)
    for y in range(90,851,125): r.line([(1050,y),(1920,y)],(24,40,58),4)
    on=min(1.0,max(0.0,(tl-2.2)/1.4))
    shower(f,1370,300,on,tl)
    bathroom_door(f,1120,910,255,540,open_k=.16+.05*math.sin(tl*1.2),light=.35,t=tl)
    pessoa(f,650,945,1.22,walk=0,marcha=0,facing=1,rimcol=PALE,rimk=.8)
    if tl>8.5: # sosok samar di balik kabut shower, sangat tipis
        a=min(.38,(tl-8.5)/3.5*.38)
        pessoa(f,1610,885,1.05,walk=0,marcha=0,facing=-1,alpha=a,rimcol=TEAL,rimk=.55)
    fin(f,bloom=.44)

@cena("S05",cap=None,prova=.65,escala="jejak kaki basah")
def s05(f,tl,d,c):
    interior(f,tl,warm=.18)
    bed(f,120,935,1.05)
    bathroom_door(f,1330,905,285,560,open_k=.10,light=.28,t=tl)
    footprints(f,tl,7)
    pessoa(f,930,945,1.2,walk=0,marcha=0,facing=-1,rimcol=TEAL,rimk=.8)
    lamp(f,620,240,.55,tl)
    fin(f,bloom=.46)

@cena("S06",cap=None,prova=.55,escala="tetangga bicara")
def s06(f,tl,d,c):
    exterior(f,tl+30,lit_idx=1,door_idx=1,door_open=.22,moon=(960,245,145))
    pessoa(f,1010,942,1.2,walk=0,marcha=0,facing=-1,rimcol=RIM,rimk=.95)
    pessoa(f,820,942,1.16,walk=0,marcha=0,facing=1,rimcol=WARM,rimk=.8)
    # penghuni lama pergi di kejauhan, berulang samar
    px=250+((tl*85)%650)
    pessoa(f,px,918,.82,walk=tl*2.8,marcha=1.0,alpha=.55,rimcol=RIM,rimk=.55)
    haze(f,790,85,(145,168,214),.34)
    fg(f,push(tl,.04,.35,pan=-6,ay=800),19,y=1049,blades=10,rimcol=(140,165,225))
    fin(f,bloom=.42)

@cena("S07",cap=None,prova=.6,escala="mengemasi tas")
def s07(f,tl,d,c):
    interior(f,tl,warm=.3)
    bed(f,150,935,1.0)
    bathroom_door(f,1380,905,270,550,light=.12,t=tl)
    bag(f,1010,945,1.25,open_k=min(1,tl/2.2))
    pessoa(f,850,945,1.2,walk=0,marcha=0,facing=1,rimcol=WARM,rimk=.85)
    lamp(f,760,245,.8,tl)
    fin(f,bloom=.42)

@cena("S08",cap=None,prova=.65,escala="shower menyala lagi")
def s08(f,tl,d,c):
    interior(f,tl,warm=.05)
    bed(f,80,940,.95)
    bag(f,760,950,1.05)
    on=min(1.0,max(0.0,(tl-.7)/1.0))
    bathroom_door(f,1260,910,310,575,open_k=.06+.20*on,light=.65*on,t=tl)
    shower(f,1400,285,on*.85,tl)
    pessoa(f,920,948,1.24,walk=0,marcha=0,facing=1,rimcol=PALE,rimk=.9)
    fin(f,bloom=.46)

@cena("S09",cap=None,prova=.7,escala="bisikan terakhir")
def s09(f,tl,d,c):
    interior(f,tl,warm=0.0)
    bed(f,40,945,.9)
    open_k=min(1.0,.18+tl*.20)
    bathroom_door(f,1180,915,340,600,open_k=open_k,light=.8,t=tl)
    shower(f,1370,275,.55,tl)
    # hantu fade-in di celah pintu
    u=max(0.0,min(1.0,(tl-.55)/1.7)); alpha=.92*u*u*(3-2*u)
    pessoa(f,1335,900,1.28,walk=0,marcha=0,facing=-1,alpha=alpha,rimcol=TEAL,rimk=1.0)
    pessoa(f,760,950,1.26,walk=0,marcha=0,facing=1,rimcol=PALE,rimk=.85)
    if tl>d-1.15: # fade to black penutup
        k=max(0.0,(d-tl)/1.15); f*=k*k
    fin(f,bloom=.48)
