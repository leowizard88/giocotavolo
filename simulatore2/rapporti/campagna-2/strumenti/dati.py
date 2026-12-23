"""dati.py FINALE(r4) : prepara in pdfd/ tutti i file che componi.py legge. Lanciare con PYTHONPATH=congelato/simulatore2:$S"""
import sys,json,gzip,os,shutil,subprocess,statistics as st
S='/tmp/claude-0/s/475558273037/scratchpad/'; D=S+'pdfd/'; fin=sys.argv[1]
w=lambda n,x: json.dump(x,open(D+n+'.json','w'),ensure_ascii=False)
prove=['v0.comp','t1.comp','r1.comp','r1b.sv','r1cap.sv','r1lane.sv','r1neu.sv','rad0.sv','rad1.sv','r1v26.sv','r1v30.sv','r1st.sv','r1np.sv','r1m6.sv','r1base.sv','a_rip.sv','a_tutto.sv','a_noM.sv','a_chiesto.sv','a_noC.sv','a_noT.sv','a_notesti.sv','a_norad.sv']
finale=['prima','dopo','prima.comp','dopo.comp','prima.mc','dopo.mc']
def gira(out,nomi): subprocess.run([sys.executable,S+'riassumi.py',out]+nomi,check=True)
gira(S+'prove.json',prove)
gira(S+'finale.json',finale);
p=json.load(open(S+'prove.json'))
for x in p.values():
    for k in ('carte','iniz','uso'): x.pop(k,None)
w('prove',p); f=json.load(open(S+'finale.json')); mc={k:f.pop(k) for k in ('prima.mc','dopo.mc')}
gira(S+'valori.json',['oggi','nuovo']); V=json.load(open(S+'valori.json')); solo=dict(f['dopo']['carte'])
for k,v in (('prima','oggi'),('dopo','nuovo')):
    f[k]['partite_valori']=V[v]['partite']
    for c in ('carte','iniz','uso'): f[k][c]=V[v][c]
for c in ('Drago volante dei novi pensieri','Fauno performativo'): f['dopo']['carte'][c]=solo[c]      # diverse in r4: solo la verifica finale
w('finale',f)
for k in ('catalogo','formula','keyword','pendenze','mana'): shutil.copy(S+k+'.json',D+k+'.json')
shutil.copy(S+f'prop/{fin}.json',D+'proposta.json')
conta=lambda n: sum(1 for _ in gzip.open(S+n+'.jsonl.gz','rt'))
altre=['base','base2','sonde','t1sonde','v0','t1','r1','r2','r3','r4','r2.comp','r3.comp','r4.comp','r4u.comp','r2v22.sv','r2v26.sv']
q={n:conta(n) for n in altre}; w('altre',{'partite':sum(q.values())+sum(x['partite'] for x in mc.values())})
n1=lambda x,d=1:f"{x:.{d}f}".replace('.',','); mg=lambda k:f"{k:,}".replace(',','.')
a,b=mc['prima.mc'],mc['dopo.mc']; E=lambda k:[v[0] for g,v in k['forze'].items() if g!='Generico']; dd=lambda k:max(E(k))-min(E(k))
print('MC',{g:[round(v[0]),round(v[1])] for g,v in a['forze'].items()},{g:[round(v[0]),round(v[1])] for g,v in b['forze'].items()},a['misure'],b['misure'],sep='\n')
json.dump({'prima':a,'dopo':b},open(S+'mc_dati.json','w'))
w('mc',{'frase':f"con l'AI più forte, che ragiona sulle risposte, passano da {n1(a['misure']['interazione_media'])} a {n1(b['misure']['interazione_media'])} ({mg(a['partite'])} partite per parte). Con quell'AI la durata sale a {n1(b['misure']['durata_mediana'],0)} turni e la distanza fra elementi scende da {n1(dd(a),0)} a {n1(dd(b),0)} punti. Il margine è di ±{n1(st.mean(v[1] for g,v in b['forze'].items() if g!='Generico'),0)} punti per elemento: conferma la direzione, non il decimale."})
w('vita',{'prova':''})
w('terreni_testo',{'frase':'Altri Terreni restano deboli anche con più mana, perché il loro testo fa danni a chi li gioca. Per quattro di loro ho provato un testo nuovo, nella tabella dopo.'})
m=lambda k,x:p[k]['misure'][x]; dp=lambda k:dd(p[k]); B='r1base.sv'
w('scartate',[["Limite di 2 mana sul Terreno iniziale",f"La distanza fra elementi passa da {n1(dp('r1b.sv'))} a {n1(dp('r1cap.sv'))}: conta ancora il testo del Terreno.","Superato dalla Radura"],
["26 o 30 vita invece di 22",f"Con 30 le partite si allungano ({n1(m(B,'durata_mediana'),0)} turni diventano {n1(m('r1v30.sv','durata_mediana'),0)}) e le difese salgono da {n1(m(B,'interazione_media'))} a {n1(m('r1v30.sv','interazione_media'))}, ma gli squilibri si allargano: distanza da {n1(dp(B))} a {n1(dp('r1v30.sv'))} ({n1(dp('r1v26.sv'))} con 26).","No"],
["Chi attacca non può difendere nel turno dopo",f"Le difese scendono da {n1(m(B,'interazione_media'))} a {n1(m('r1st.sv','interazione_media'))} per partita. L'opposto di quello che serve.","No"],
["Chi comincia non pesca al primo turno",f"Chi comincia vince solo il {n1(m('r1np.sv','primo_vince_pct'))}%.","No"],
["Mano iniziale di 6 carte invece di 5",f"Turni a vuoto da {n1(m(B,'turni_a_vuoto_pct'))}% a {n1(m('r1m6.sv','turni_a_vuoto_pct'))}%, il resto è uguale.","Inutile"],
["Correggere solo le carte",f"41 carte cambiate, distanza competitiva da {n1(dp('t1.comp'))} a {n1(dp('r1.comp'))}.","Non basta"]])
w('campagne',[["Gioco di oggi",mg(q['v0']+p['v0.comp']['partite']),"Carte e regole attuali","Trovare il difetto"],
["Carte di prova",mg(q['base']+q['base2']+q['sonde']+q['t1sonde']),"Creature e Terreni senza testo aggiunti","Formula, keyword, mana"],
["Terreni e carte livellati",mg(q['t1']+q['r1']+p['t1.comp']['partite']+p['r1.comp']['partite']),"Prima proposta","Dimostra che non basta"],
["Regole una alla volta",mg(sum(p[k]['partite'] for k in p if k.endswith('.sv'))+q['r2v22.sv']+q['r2v26.sv']),"Mazzi competitivi","Scegliere le regole"],
["Proposta con la Radura",mg(sum(q[k] for k in ('r2','r3','r4','r2.comp','r3.comp','r4.comp','r4u.comp'))),"Quattro versioni","Rifinire le carte"],
["Verifica finale",mg(sum(f[k]['partite'] for k in f)),"Oggi e proposta, semi nuovi","I numeri di pagina 1 e 2"],
["Controllo con AI più forte",mg(sum(x['partite'] for x in mc.values())),"Oggi e proposta","Il risultato dipende da chi gioca?"]])
exec(open(S+'testi_carte.py').read())
