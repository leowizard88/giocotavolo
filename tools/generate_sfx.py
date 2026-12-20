#!/usr/bin/env python3
"""SFX favola generati proceduralmente: sintesi morbida, niente glitch/clipping.
Ogni suono: inviluppo dolce, fade in/out, picco normalizzato a 0.68, DC rimosso."""
import math, os, struct, wave

SR=44100
OUT=os.path.join(os.path.dirname(__file__),"..","assets","sfx")

def env(t,dur,attack=0.012):
    a=min(1.0,t/max(attack,1e-4))
    r=max(0.0,1.0-t/dur)
    return a*(r**1.6)

def tone(freq,dur,vol=0.5,slide=0.0,harmonics=(1.0,0.32,0.1),attack=0.012,delay=0.0,total=None):
    total=total or (delay+dur)
    n=int(total*SR); buf=[0.0]*n
    phase=0.0
    for i in range(n):
        t=i/SR-delay
        if t<0 or t>dur: continue
        f=freq*(1.0+slide*(t/dur))
        phase+=2*math.pi*f/SR
        v=sum(h*math.sin(phase*(j+1)) for j,h in enumerate(harmonics))
        buf[i]+=vol*v*env(t,dur,attack)
    return buf

def noise(dur,vol=0.3,lp=0.08,delay=0.0,total=None,seed=7):
    total=total or (delay+dur)
    n=int(total*SR); buf=[0.0]*n; state=0.0; x=seed
    for i in range(n):
        t=i/SR-delay
        if t<0 or t>dur: continue
        x=(1103515245*x+12345)%(2**31)
        white=(x/2**30)-1.0
        state+=lp*(white-state)  # lowpass morbido, niente fruscio duro
        buf[i]+=vol*state*3.2*env(t,dur,0.02)
    return buf

def mix(*bufs):
    n=max(len(b) for b in bufs); out=[0.0]*n
    for b in bufs:
        for i,v in enumerate(b): out[i]+=v
    return out

def save(name,buf,peak=0.68):
    # rimuovi DC, fade finale 12ms, normalizza picco (mai clipping)
    mean=sum(buf)/len(buf); buf=[v-mean for v in buf]
    fade=int(0.012*SR)
    for i in range(fade):
        buf[-1-i]*=i/fade; buf[i]*=min(1.0,i/(0.004*SR))
    mx=max(abs(v) for v in buf) or 1.0
    buf=[v*peak/mx for v in buf]
    os.makedirs(OUT,exist_ok=True)
    path=os.path.join(OUT,name+".wav")
    with wave.open(path,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in buf))
    print(name, round(len(buf)/SR,2),"s peak",round(max(abs(v) for v in buf),3))

def arp(freqs,step=0.09,dur=0.42,vol=0.42):
    return mix(*[tone(f,dur,vol,delay=i*step,total=step*len(freqs)+dur) for i,f in enumerate(freqs)])

# scala pentatonica favola (Do maggiore)
C5,D5,E5,G5,A5,C6,E6,G6=523.25,587.33,659.25,783.99,880.0,1046.5,1318.5,1568.0
save("hover",   tone(E6,0.14,0.20,attack=0.008),peak=0.34)
save("click",   mix(tone(C6,0.16,0.34),tone(G5,0.12,0.2,delay=0.03,total=0.2)),peak=0.5)
save("draw",    mix(noise(0.34,0.16,lp=0.05),tone(G5,0.3,0.22,slide=0.25,delay=0.05,total=0.42)),peak=0.52)
save("terrain", mix(arp([C5,E5,G5,C6],0.11,0.7,0.4),noise(0.8,0.1,lp=0.03,total=1.15)),peak=0.68)
save("creature",mix(arp([E5,G5,A5],0.08,0.4,0.4),tone(C5,0.35,0.2,delay=0.02,total=0.6)),peak=0.62)
save("structure",mix(tone(196,0.5,0.42,harmonics=(1,0.5,0.22)),tone(G5,0.45,0.26,delay=0.14,total=0.65),noise(0.3,0.1,lp=0.04,total=0.65)),peak=0.64)
save("drag",    noise(0.28,0.13,lp=0.06),peak=0.4)
save("cover",   mix(tone(E5,0.4,0.36,slide=-0.12),tone(C5,0.45,0.3,delay=0.12,total=0.62)),peak=0.6)
save("attack",  mix(tone(G5,0.34,0.36,slide=0.55),noise(0.3,0.12,lp=0.09,total=0.38)),peak=0.6)
save("impact",  mix(tone(147,0.42,0.55,harmonics=(1,0.55,0.25)),noise(0.26,0.2,lp=0.05,total=0.46),tone(E5,0.3,0.18,delay=0.03,total=0.46)),peak=0.68)
save("damage",  tone(A5,0.36,0.36,slide=-0.34,harmonics=(1,0.28,0.08)),peak=0.56)
save("destroy", mix(arp([G5,E5,C5],0.13,0.55,0.36),noise(0.7,0.18,lp=0.035,total=0.95),tone(98,0.8,0.4,harmonics=(1,0.5,0.2),total=0.95)),peak=0.68)
save("magic",   mix(arp([C6,E6,G6,E6],0.07,0.5,0.3),tone(C5,0.7,0.16,total=0.85)),peak=0.6)
save("trap",    mix(tone(E5,0.2,0.4),tone(C5,0.42,0.42,delay=0.13,total=0.62),noise(0.18,0.14,lp=0.07,delay=0.1,total=0.62)),peak=0.64)
save("phase",   arp([G5,C6],0.1,0.36,0.34),peak=0.54)
save("victory", arp([C5,E5,G5,C6,E6,G6],0.13,0.85,0.42),peak=0.68)
save("defeat",  arp([A5,G5,E5,C5],0.17,0.8,0.38),peak=0.62)
print("SFX generati in",OUT)
