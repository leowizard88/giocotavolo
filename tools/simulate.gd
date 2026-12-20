extends SceneTree
# IA contro IA: stesso mazzo Botanico per entrambi, partite complete headless.
# Uso: godot --headless --script tools/simulate.gd -- 100
# Regole: fasi (pesca, continuativi, produzioni, principale+spostamento,
# combattimento, finale), identita' di mana, strutture 2/3 colpi,
# vegetali capacita' base 0 senza contenitore, magie per categoria.

const B="Botanico"; const S="Sangue"; const G="Generico"; const L="Luce"
var CARDS={
"Campo agricolo":["T",{},{B:1},2],"Praterie":["T",{},{B:1},3],"Campi giurati":["T",{},{B:1},3],
"Serra di Yuva":["T",{},{B:2},1],"Mercato":["T",{},{},0],"Promontorio Fatato":["T",{},{B:1},2],
"Foresta degli spiriti animali":["T",{},{L:1,B:1},1],"Purghe di Porcupine":["T",{},{S:1},0],
"Sede del seme":["S",{B:2},0,0,true],"Falciatore":["S",{B:1,G:2},0,0,true],
"Casa fungo":["S",{B:1,G:2},0,0,false],"Granaio":["S",{G:1},0,0,false],
"Caverna":["S",{G:1},0,0,false],"Triste castello":["S",{B:1,G:3},0,0,false],
"Agricoltore solitario":["C",{B:1,G:1},0,2,"Agricoltore"],
"Piccolo uomo verdura":["C",{B:1},0,1,"Bestia Vegetale"],
"Maiale":["C",{B:1,G:1},1,2,"Bestia"],"Bombospino":["C",{B:1,G:1},1,4,"Bestia Arbusto"],
"Cavalier Arbusto":["C",{B:2,G:1},2,2,"Arbusto Guerriero"],
"Negania dei Fiori":["C",{B:2,G:1},3,3,"Bestia"],
"Florucertola":["C",{B:2,G:2},2,1,"Bestia"],
"Grande uomo verdura":["C",{B:1,G:3},4,5,"Bestia Vegetale"],
"Semitrappola":["trap",{B:3}],"Parassita del maiale":["magic",{B:1}],
"Sacca di Poter":["quick",{B:3}]}
var DECK=["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Mercato",
"Promontorio Fatato","Foresta degli spiriti animali","Purghe di Porcupine",
"Sede del seme","Falciatore","Casa fungo","Granaio","Caverna","Triste castello",
"Agricoltore solitario","Agricoltore solitario","Agricoltore solitario","Agricoltore solitario",
"Piccolo uomo verdura","Piccolo uomo verdura","Piccolo uomo verdura","Piccolo uomo verdura",
"Maiale","Maiale","Maiale","Maiale","Bombospino","Bombospino",
"Cavalier Arbusto","Cavalier Arbusto","Negania dei Fiori","Negania dei Fiori","Negania dei Fiori",
"Florucertola","Florucertola","Grande uomo verdura","Semitrappola","Semitrappola",
"Parassita del maiale","Sacca di Poter"]

func new_player(rng):
	var deck=DECK.duplicate(); deck.erase("Campo agricolo"); deck.shuffle()
	# shuffle con rng seminato per riproducibilita'
	for i in range(deck.size()-1,0,-1):
		var j=rng.randi_range(0,i); var t=deck[i]; deck[i]=deck[j]; deck[j]=t
	var p={"life":25,"deck":deck,"hand":[],"mana":{},"veg":0,
		"lanes":[{"card":"Campo agricolo","age":1,"structures":[],"creatures":[],"trap":"","cubes":0},null,null],
		"played":{},"decisive":{},"grave":[],"rinv":0}
	for i in 5: p.hand.append(p.deck.pop_back())
	var has_t=false
	for c in p.hand: if CARDS[c][0]=="T": has_t=true
	if not has_t:
		for i in p.deck.size():
			if CARDS[p.deck[i]][0]=="T":
				var t=p.deck[i]; p.deck[i]=p.hand[0]; p.hand[0]=t; break
	return p

func capacity(p):
	var cap=0
	for l in p.lanes:
		if l:
			for s in l.structures: if s.card=="Sede del seme": cap+=[10,20,30][s.get("level",1)-1]
			for cr in l.creatures:
				if cr.card=="Bombospino": cap+=5
				if cr.card=="Piccolo uomo verdura": cap+=1
	return cap

func gain(p,n): p.veg=min(capacity(p),p.veg+n+p.rinv)

func can_pay(p,cost):
	var pool=p.mana.duplicate()
	for k in cost.keys():
		if k==G: continue
		if pool.get(k,0)<cost[k]: return false
		pool[k]-=cost[k]
	var total=0
	for k in pool.keys(): total+=pool[k]
	return total>=cost.get(G,0)

func pay(p,cost):
	for k in cost.keys():
		if k!=G: p.mana[k]=p.mana.get(k,0)-cost[k]
	var g=cost.get(G,0)
	for k in p.mana.keys():
		var take=min(g,p.mana[k]); p.mana[k]-=take; g-=take
		if g<=0: break

func identity(name):
	var c=CARDS[name]
	if c[0]=="T":
		var ids=c[2].keys()
		return ids if not ids.is_empty() else [G]
	var ids=[]
	for k in c[1].keys(): if k!=G: ids.append(k)
	return ids if not ids.is_empty() else [G]

func deaths(players):
	for p in players:
		for l in p.lanes:
			if not l: continue
			for cr in l.creatures.duplicate():
				if cr.hp<=0:
					if cr.card=="Grande uomo verdura": gain(p,5)
					l.creatures.erase(cr)
			for s in l.structures.duplicate():
				if s.hits>=s.max:
					for cr in l.creatures:
						if cr.covered==s: cr.covered=null
					l.structures.erase(s)

func mark(p,dict_name,card):
	p[dict_name][card]=p[dict_name].get(card,0)+1

func try_play(p,e):
	for c in p.hand.duplicate():
		if CARDS[c][0]=="T":
			for i in 3:
				if p.lanes[i]==null:
					p.hand.erase(c)
					p.lanes[i]={"card":c,"age":0,"structures":[],"creatures":[],"trap":"","cubes":0}
					mark(p,"played",c); return true
	var order=p.hand.duplicate()
	order.sort_custom(func(a,b):
		var pa=0 if a in ["Sede del seme","Bombospino"] else 1 if CARDS[a][0]=="C" else 2 if CARDS[a][0]=="S" else 3
		var pb=0 if b in ["Sede del seme","Bombospino"] else 1 if CARDS[b][0]=="C" else 2 if CARDS[b][0]=="S" else 3
		if pa!=pb: return pa<pb
		var ca=0; for v in CARDS[a][1].values(): ca+=v
		var cb=0; for v in CARDS[b][1].values(): cb+=v
		return ca>cb)
	for c in order:
		var kind=CARDS[c][0]; var cost=CARDS[c][1]
		if not can_pay(p,cost): continue
		if kind=="S":
			var lanes=[]
			for l in p.lanes: if l: lanes.append(l)
			lanes.sort_custom(func(a,b): return CARDS[a.card][3]>CARDS[b.card][3])
			for l in lanes:
				if l.structures.size()<CARDS[l.card][3]:
					pay(p,cost); p.hand.erase(c)
					l.structures.append({"card":c,"hits":0,"max":3 if CARDS[c][4] else 2,"level":1})
					mark(p,"played",c); return true
		elif kind=="C":
			var cand=[]
			for i in 3:
				var l=p.lanes[i]
				if l:
					var ok=false
					for id in identity(c):
						if CARDS[l.card][2].has(id) or id==G: ok=true
					if ok: cand.append([l.creatures.size(),i,l])
			cand.sort_custom(func(a,b): return a[0]<b[0])
			if not cand.is_empty():
				var l=cand[0][2]; pay(p,cost); p.hand.erase(c)
				l.creatures.append({"card":c,"atk":CARDS[c][2],"hp":CARDS[c][3],
					"sick":true,"covered":null,"lane":cand[0][1],"maxhp":CARDS[c][3],"infected":false,"temp":0})
				if l.card=="Serra di Yuva" and p.veg>=1 and p.mana.get(B,0)>=1:
					p.veg-=1; p.mana[B]-=1; l.cubes+=1
				mark(p,"played",c); return true
		elif kind=="trap":
			for l in p.lanes:
				if l and l.trap=="":
					pay(p,cost); p.hand.erase(c); l.trap=c
					mark(p,"played",c); return true
		elif kind in ["magic","quick"]:
			if c=="Parassita del maiale":
				var targets=[]
				for l in e.lanes:
					if l:
						for cr in l.creatures:
							if not cr.covered: targets.append(cr)
				if not targets.is_empty():
					targets.sort_custom(func(a,b): return a.atk>b.atk)
					pay(p,cost); p.hand.erase(c)
					var countered=false
					for l in e.lanes:
						if l and l.cubes>0 and p.veg>=0:
							l.cubes-=1; gain(e,1); countered=true; break
					if not countered: targets[0].infected=true
					mark(p,"played",c); deaths([p,e]); return true
			if c=="Sacca di Poter":
				var hurt=[]
				for l in p.lanes:
					if l:
						for cr in l.creatures:
							if cr.hp<cr.maxhp: hurt.append(cr)
				if not hurt.is_empty():
					pay(p,cost); p.hand.erase(c)
					hurt[0].hp=hurt[0].maxhp
					if hurt.size()>1: hurt[1].hp=hurt[1].maxhp; gain(p,2)
					mark(p,"played",c); return true
	return false

func play_turn(p,e):
	if not p.deck.is_empty(): p.hand.append(p.deck.pop_back())
	else: p.life-=1
	for l in p.lanes:
		if l:
			for cr in l.creatures:
				if cr.card=="Agricoltore solitario" and cr.covered: gain(p,1)
				if cr.covered and cr.covered.card=="Granaio": cr.hp+=1
	for l in p.lanes:
		if l and l.age>0:
			for k in CARDS[l.card][2].keys():
				p.mana[k]=p.mana.get(k,0)+CARDS[l.card][2][k]
			if l.card=="Campo agricolo":
				for cr in l.creatures:
					if CARDS[cr.card][4].contains("Agricoltore"): gain(p,1)
			if l.card=="Campi giurati":
				for cr in l.creatures:
					if CARDS[cr.card][4].contains("Agricoltore"): p.mana[B]=p.mana.get(B,0)+1; break
			if l.card=="Promontorio Fatato" and p.mana.get(B,0)>0 and capacity(p)>p.veg:
				p.mana[B]-=1; gain(p,1)
			if l.card=="Mercato":
				if p.veg>=3 and p.grave.has("Agricoltore solitario"):
					p.veg-=3; p.grave.erase("Agricoltore solitario"); p.hand.append("Agricoltore solitario")
				elif p.veg>=2: p.veg-=2; p.mana[B]=p.mana.get(B,0)+1
				elif p.veg>=1 and p.life<25: p.veg-=1; p.life+=1
			if CARDS[l.card][2].keys()==[B]:
				for cr in l.creatures:
					if cr.card=="Negania dei Fiori": p.mana[B]=p.mana.get(B,0)+1
	var guard=0
	while try_play(p,e) and guard<30: guard+=1
	for l in p.lanes:
		if l:
			var free=null
			for s in l.structures:
				var occupied=false
				for cr in l.creatures:
					if cr.covered==s: occupied=true
				if not occupied: free=s
			for cr in l.creatures:
				if cr.card=="Agricoltore solitario" and not cr.covered and free:
					cr.covered=free; break
	for l in p.lanes:
		if l:
			for s in l.structures:
				if s.card=="Sede del seme" and s.level<3 and can_pay(p,{B:4 if s.level==1 else 7}):
					pay(p,{B:4 if s.level==1 else 7}); s.level+=1
			for cr in l.creatures:
				if cr.card=="Florucertola" and p.veg>=1: p.veg-=1; cr.temp+=1
	if p.veg>=3 and p.grave.has("Cavalier Arbusto"):
		for i in 3:
			if p.lanes[i] and CARDS[p.lanes[i].card][2].has(B):
				p.veg-=3; p.grave.erase("Cavalier Arbusto")
				p.lanes[i].creatures.append({"card":"Cavalier Arbusto","atk":2,"hp":2,"sick":true,"covered":null,"lane":i,"maxhp":2,"infected":false,"temp":0})
				break
	for l in p.lanes:
		if l and p.veg>=3 and e.life<=3:
			for s in l.structures:
				if s.card=="Falciatore":
					p.veg-=3; e.life-=3; mark(p,"decisive","Falciatore")
	for li in 3:
		var l=p.lanes[li]
		if not l: continue
		for cr in l.creatures.duplicate():
			if cr.sick or cr.covered or cr.atk<=0: continue
			var el=e.lanes[li]
			if el and el.card=="Purghe di Porcupine": cr.hp-=1; deaths([p,e])
			if cr.hp<=0: continue
			if el and el.trap!="":
				el.trap=""; cr.hp-=cr.hp; e.rinv+=1; mark(e,"decisive","Semitrappola")
				deaths([p,e]); continue
			var defs=[]
			if el:
				for d in el.creatures:
					if not d.covered: defs.append(d)
			var eatk=cr.atk+cr.temp
			if defs.is_empty():
				e.life-=eatk
				if e.life<=0: mark(p,"decisive",cr.card)
			else:
				defs.sort_custom(func(a,b): return a.hp<b.hp)
				var d=defs[0]
				var dhp=d.hp+(1 if el.card=="Praterie" and el.structures.size()>=CARDS[el.card][3] else 0)
				if eatk>=dhp or cr.hp>d.atk:
					if cr.card=="Florucertola":
						d.hp-=eatk; deaths([p,e])
						if d.hp>0: cr.hp-=d.atk; deaths([p,e])
					else:
						d.hp-=eatk; cr.hp-=d.atk; deaths([p,e])
				elif not el.structures.is_empty():
					el.structures[0].hits+=1; deaths([p,e])
			if e.life<=0: return
	p.mana.clear()
	for l in p.lanes:
		if l:
			l.age+=1
			for cr in l.creatures: cr.sick=false; cr.temp=0

func _init():
	var args=OS.get_cmdline_user_args()
	var n=int(args[0]) if args.size()>0 else 100
	var wins={0:0,1:0,-1:0}; var total_turns=0; var max_turns=0
	var played={}; var decisive={}
	for i in n:
		var rng=RandomNumberGenerator.new(); rng.seed=1000+i
		var players=[new_player(rng),new_player(rng)]
		var winner=-1; var turns=120
		for turn in range(1,121):
			var done=false
			for side in 2:
				play_turn(players[side],players[1-side])
				if players[1-side].life<=0: winner=side; turns=turn; done=true; break
				if players[side].life<=0: winner=1-side; turns=turn; done=true; break
			if done: break
		wins[winner]+=1; total_turns+=turns; max_turns=max(max_turns,turns)
		for p in players:
			for k in p.played.keys(): played[k]=played.get(k,0)+p.played[k]
			for k in p.decisive.keys(): decisive[k]=decisive.get(k,0)+p.decisive[k]
	print("PARTITE ",n)
	print("VITTORIE primo ",wins[0]," secondo ",wins[1]," timeout ",wins[-1])
	print("TURNI media ",roundi(float(total_turns)/n)," massimo ",max_turns)
	var never=[]
	for c in DECK:
		if not played.has(c) and not never.has(c): never.append(c)
	print("MAI GIOCATE ",never)
	print("GIOCATE ",played)
	print("DECISIVE ",decisive)
	quit()
