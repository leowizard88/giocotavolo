import re,sys
els={}; cur=None
for l in open(sys.argv[1]):
    if l.startswith('== '): cur=l[3:].strip(); els[cur]=[]
    m=re.match(r'\s*([+-][\d.]+) ±([\d.]+) \(ristretto ([+-][\d.]+)\) (.{34}) (\S+(?: \S+)?)\s+c(\d+) p(\d+) s(\d+) (\d+)/(\d+) usata (\d+)%(?: INIZIALE ([+-][\d.]+))?',l)
    if m and cur: els[cur].append(m.groups())
print(open(sys.argv[1]).readline().strip())
for e,v in els.items():
    print('\n##',e)
    for t in ('Creatura','Terreno','Struttura','Magia','Incantesimo'):
        r=[x for x in v if x[4].startswith(t[:6].strip())]
        if r: print(t+':',' | '.join(f"{x[3].strip()[:22]} {x[2]} c{x[5]}"+(f" {x[8]}/{x[9]}" if t=='Creatura' else (f" p{x[6]} I{x[11]}" if t=='Terreno' else ''))+(f" u{x[10]}" if int(x[10])<50 else '') for x in r if t in('Creatura','Terreno') or abs(float(x[2]))>1.0))
