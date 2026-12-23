"""ottimo.py BASE(nome valori) PROPOSTA_BASE OUT [max_cambi] : poche modifiche intere che pareggiano elementi e carte.
Modello: valore(carta) cambia di pendenza*unita'; forza di punta dell'elemento = somma sui mazzi competitivi attesi."""
import sys,json,pickle,random,re,statistics as st,collections
from punta import gruppi_di
from paesaggio.esperimenti.casuali import *
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.proposta import applica_proposta
S='/tmp/claude-0/s/475558273037/scratchpad/'
PE=float(sys.argv[5]) if len(sys.argv)>5 else 0.012; PR=float(sys.argv[6]) if len(sys.argv)>6 else 0.012
PEND=json.load(open(S+'pendenze.json'))
def val_a(a): return PEND['a']*a+PEND['a2']*a*a
def val_v(v): return PEND['v']*v+PEND['v2']*v*v
def val_c(c): return PEND['c']*c+PEND['c2']*c*c
def attesi(g,C,valori,n):
    k=collections.Counter()
    for i in range(n):
        nomi,ini=mazzo_casuale(g,C,random.Random(f'{g}{i}'),valori=valori)
        k.update(nomi); k['iniziale:'+ini]+=1
    return {x:y/n for x,y in k.items()}
def main():
    base,prop,out=sys.argv[1:4]; mx=int(sys.argv[4]) if len(sys.argv)>4 else 60
    P=json.load(open(prop)); C0=carte_predefinite(); C,_,_=applica_proposta(C0,P)
    V=pickle.load(open(S+base+'.jsonl.gz.val','rb')); W=gruppi_di(S+base+'.txt'); real=gruppi_di(S+base+'.comp.txt')
    V={g:dict(v) for g,v in V.items()}
    # Terreni ritoccati a mano dopo la stima: effetto previsto sull'iniziale
    for nome,d in json.load(open(S+'ritocchi_terreni.json')).items():
        for g in V:
            if 'iniziale:'+nome in V[g]: V[g]['iniziale:'+nome]+=d*PEND['mana_iniziale']
            if nome in V[g]: V[g][nome]+=d*PEND['mana']
    na={g:attesi(g,C,None,300) for g in GRUPPI}
    def forze(V):
        nc={g:attesi(g,C,V[g],160) for g in GRUPPI}
        r={g:W[g]+sum(n*(V[g].get(x,0)) for x,n in nc[g].items())-sum(n*V0[g].get(x,0) for x,n in na[g].items()) for g in GRUPPI}
        m=st.mean(r.values()); return nc,{g:50+(r[g]-m)+corr[g] for g in GRUPPI}
    V0={g:dict(v) for g,v in V.items()}; corr={g:0 for g in GRUPPI}
    Vm=pickle.load(open(S+base+'.jsonl.gz.val','rb')); V_=V; V0s=V0
    V0={g:dict(v) for g,v in Vm.items()}; _,pre=forze(V0); corr={g:(0 if g in __import__('os').environ.get('CORR0','').split(',') else 0.7*(real[g]-pre[g])) for g in GRUPPI}   # correzione col misurato
    V0=V0s
    nc,F=forze(V); print('partenza',{g:round(x,1) for g,x in F.items()})
    fissi=set(json.load(open(S+'fissi.json')))
    stato={n:dict(c=C[n].costo_totale,a=C[n].attacco,v=C[n].vita) for n in C}
    dove={n:[g for g in GRUPPI if n in V[g]] for n in C}
    media=lambda n,V:st.mean(V[g][n] for g in dove[n])
    delta=collections.Counter(); fatti=collections.OrderedDict()
    R={g:W[g] for g in GRUPPI}
    def mosse(n):
        c=C[n]; s=stato[n]; m=[]
        if c.fuori_mazzo or c.tipo=='Terreno' or n in fissi or not dove[n]: return m
        o=dict(c=C0[n].costo_totale,a=C0[n].attacco,v=C0[n].vita)
        if c.tipo=='Creatura':
            for k,f in (('a',val_a),('v',val_v)):
                if k=='a' and o['a']==0 and o['v']>=3: continue
                for d in (1,-1):
                    x=s[k]+d
                    if x<(1 if k=='v' else 0) or abs(x-o[k])>(2 if o['c']>=6 else 1): continue
                    if k=='a' and o['a']>=1 and x==0: continue
                    m.append((k,d,f(x)-f(s[k])))
        for d in (1,-1):
            x=s['c']+d
            if x<0 or (x==0 and o['c']>0) or abs(x-o['c'])>(1 if o['c']<5 else 2) or (o['c']==0): continue
            m.append(('c',d,val_c(x)-val_c(s['c'])))
        return m
    def costo_val(n,x): # fuori fascia: penalità
        t=C[n].tipo; lo,hi=(0.0,2.6) if t=='Creatura' else (-1.0,1.6)
        return max(0,lo-x)**2+max(0,x-hi)**2
    for giro in range(mx*2):
        me={g:F[g]-50 for g in GRUPPI}; mr={g:R[g]-50 for g in GRUPPI}; best=None
        for n in C:
            for k,d,dv in mosse(n):
                g0=dove[n]; x=media(n,V)
                gua=costo_val(n,x)-costo_val(n,x+dv)
                fp={g:me[g]+(nc[g].get(n,0)*1.0+0.25)*dv if g in g0 else me[g] for g in GRUPPI}; mm=st.mean(fp.values())
                rp={g:mr[g]+na[g].get(n,0)*dv if g in g0 else mr[g] for g in GRUPPI}; rm=st.mean(rp.values())
                gp=sum(v*v for v in me.values())-sum((v-mm)**2 for v in fp.values())
                gr=sum(v*v for v in mr.values())-sum((v-rm)**2 for v in rp.values())
                nuova=0 if n in fatti else 1
                torna=-0.5 if n in fatti and abs(stato[n][k]+d-dict(c=C0[n].costo_totale,a=C0[n].attacco,v=C0[n].vita)[k])<abs(stato[n][k]-dict(c=C0[n].costo_totale,a=C0[n].attacco,v=C0[n].vita)[k]) else 0
                o0=dict(c=C0[n].costo_totale,a=C0[n].attacco,v=C0[n].vita); gia=sum(abs(stato[n][q]-o0[q]) for q in 'cav')
                tot=0.55*gua+PE*gp+PR*gr-0.28*nuova-0.18-0.5*max(0,gia-1)+torna
                if best is None or tot>best[0]: best=(tot,n,k,d,dv)
        if best is None or best[0]<=0 or (len(fatti)>=mx and best[1] not in fatti): break
        _,n,k,d,dv=best; stato[n][k]+=d; fatti[n]=1
        for g in dove[n]: V[g][n]+=dv; R[g]+=na[g].get(n,0)*dv
        m=st.mean(R.values()); R={g:x-m+50 for g,x in R.items()}
        nc,F=forze(V)
    for n in list(fatti):
        o=C0[n]; s=stato[n]; camb={}
        if s['a']!=o.attacco: camb['attacco']=s['a']
        if s['v']!=o.vita: camb['vita']=s['v']
        if s['c']!=o.costo_totale:
            co=dict(o.costo); d=s['c']-o.costo_totale
            while d>0: co['Generico']=co.get('Generico',0)+1; d-=1
            while d<0:
                k='Generico' if co.get('Generico') else max(co,key=co.get); co[k]-=1; d+=1
                if not co[k]: del co[k]
            camb['costo']=co
        if camb: P['carte'].setdefault(n,{}).update(camb)
    json.dump(P,open(out,'w'),ensure_ascii=False,indent=1)
    print('punta prevista',{g:round(x,1) for g,x in F.items()}); print('casuale prevista',{g:round(x,1) for g,x in R.items()}); print(len(fatti),'carte')
    for g in GRUPPI:
        for n in fatti:
            if dove[n]==[g] or (g=='Generico' and len(dove[n])>1):
                o=C0[n]; s=stato[n]; 
                print(f"{g[:4]} {n[:34]:34s} {o.tipo[:9]:9s} c{o.costo_totale}→{s['c']} {o.attacco}/{o.vita}→{s['a']}/{s['v']}  valore {media(n,V0):+.1f}→{media(n,V):+.1f}")
main()
