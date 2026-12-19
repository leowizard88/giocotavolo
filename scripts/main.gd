extends Node3D
# Paesaggio v2 - solo carte di Leonardo. Valori TEST: vita 25, mazzo ~40, mano 5.
const EL_COLORS = {"Sangue": Color(0.85,0.15,0.2), "Luce": Color(1,0.85,0.2), "Meccanico": Color(0.55,0.55,0.6), "Mente": Color(0.25,0.45,0.95), "Botanico": Color(0.2,0.75,0.3), "Generico": Color(0.6,0.6,0.6)}
const PHASES = ["Pesca","Effetti continuativi","Mantenimenti speciali","Produzioni","Mantenimenti normali","Principale","Combattimento","Secondaria","Finale"]
var rng = RandomNumberGenerator.new()
var cam: Camera3D
var ui: CanvasLayer
var hand_layer: Control
var card_view: TextureRect
var deck_node: Node3D
var info_label: Label
var phase_label: Label
var mana_label: Label
var life_label: Label
var log_label: Label

var phase_idx = 5
var turn_owner = 0 # 0 player 1 ai
var turn_num = 1
var moves_left = 1
var selected_hand = -1
var selected_attacker = null
var drag_creature = null
var drag_start = Vector2.ZERO
var dragging = false
var animated = [] # {node, base_y, speed, phase, sway}
var pickables = [] # {node, kind, side, lane, ref}
var players = []
var game_over = false
var screenshot_mode = false

func C(name, kind, cost, text, atk=0, hp=0, prod={}, slots=0, subtype="", defensive=false):
	return {"name":name,"kind":kind,"cost":cost,"text":text,"atk":atk,"hp":hp,"prod":prod,"slots":slots,"subtype":subtype,"defensive":defensive}

func card_pool():
	return [
	C("Praterie","Terreno",{},"Se tutti gli slot struttura sono occupati, le creature su questo terreno hanno +1 vita.",0,0,{"Botanico":1},3),
	C("Campo agricolo","Terreno",{},"Se un Agricoltore e' presente: +1 vegetale ogni turno.",0,0,{"Botanico":1},2),
	C("Campi giurati","Terreno",{},"Se un Agricoltore e' presente produce 1 mana Botanico in piu'.",0,0,{"Botanico":1},3),
	C("Serra di Yuva","Terreno",{},"Creatura entra: puoi pagare 1 vegetale e 1 Botanico, crea token Magia trappola Cubo di pseudohumus, senza limite.",0,0,{"Botanico":2},1),
	C("Mercato","Terreno",{},"1 vegetale: cura 1. 2 vegetali: 1 mana Botanico. 3 vegetali: rianima Agricoltore costo <=4.",0,0,{},0),
	C("Giardini superiori","Terreno",{},"Mantenimento 2 vegetali. Solo Trascendenza attacca qui.",0,0,{"Botanico":2},2),
	C("Promontorio Fatato","Terreno",{},"A inizio produzione puoi trasformare mana prodotto in vegetali.",0,0,{"Botanico":1},2),
	C("Purghe di Porcupine","Terreno",{},"Creature avversarie che attaccano qui subiscono 1 danno.",0,0,{"Sangue":1},0),
	C("Luria (Citta)","Terreno",{},"Terreno ricco. +1 vita a inizio turno per ogni tre creature in struttura.",0,0,{"Luce":2},2),
	C("Rovine proibite","Terreno",{},"Terreno maledetto. Fine turno: distruggi creatura/struttura o perdi 2 vita.",0,0,{"Luce":3},1),
	C("Foresta degli spiriti animali","Terreno",{},"Terreno speciale Luce/Botanico.",0,0,{"Luce":1,"Botanico":1},1),
	C("Monti dei miracoli","Terreno",{},"Terreno speciale Luce/Mente.",0,0,{"Luce":1,"Mente":1},1),
	C("Yorkweather City","Terreno",{},"Se strutture in ogni slot: tue creature +1/+1.",0,0,{"Meccanico":1},3),
	C("Centrale di produzione R-13","Terreno",{},"Terreno ricco Meccanico.",0,0,{"Meccanico":2},2),
	C("Big EB 7600","Terreno",{},"Terreno maledetto. Tue creature +2/+2, con prezzo a fine turno.",0,0,{"Meccanico":3},1),
	C("Granaio","Struttura",{"Generico":1},"La creatura ospitata cura +1 vita al turno.",0,0,{},0),
	C("Caverna","Struttura",{"Generico":1},"La creatura ospitata riflette: +1 vita massima dal prossimo turno.",0,0,{},0),
	C("Sede del seme","Struttura",{"Botanico":2},"Difensiva. Contiene fino a 10 vegetali. Livelli 20/30.",0,0,{},0,"",true),
	C("Falciatore per disabilitazioni","Struttura",{"Botanico":1,"Generico":2},"Difensiva. Spendi vegetali: danni pari ai vegetali spesi (max 3).",0,0,{},0,"",true),
	C("Casa fungo","Struttura",{"Botanico":1,"Generico":2},"Copre solo Bestie; all'uscita puo' clonarsi per 5 vegetali.",0,0,{},0),
	C("Triste castello di Caroto","Struttura",{"Botanico":1,"Generico":3},"Creatura coperta depressa; all'uscita Incorruttibile e Rinvigorisci.",0,0,{},0),
	C("Fonderia BioTech","Struttura",{"Meccanico":1},"Supporto. Genera 1 ingranaggio a turno, 2 con Ingegnere.",0,0,{},0),
	C("Raffinamento BioTech","Struttura",{"Meccanico":1},"Supporto. Upgrade e counter pagando ingranaggi.",0,0,{},0),
	C("Maiale","Creatura",{"Botanico":1,"Generico":1},"Un maiale diverso dagli altri maiali.",1,2,{},"Bestia"),
	C("Agricoltore solitario","Creatura",{"Botanico":1,"Generico":1},"Se coperto: +1 vegetale a turno.",0,2,{},"Agricoltore"),
	C("Botanico zombie","Creatura",{"Botanico":1,"Sangue":2},"1 vegetale: pesca e scarta. 3 vita: crea un vegetale.",1,2,{},"Studioso"),
	C("Piccolo uomo verdura","Creatura",{"Botanico":1},"Conta come vegetale. Con Agricoltore: +1 vegetale.",0,1,{},"Bestia Vegetale"),
	C("Florucertola","Creatura",{"Botanico":2,"Generico":2},"Attacca sempre per prima. 1 vegetale: +1 attacco.",2,1,{},"Bestia"),
	C("Negania dei Fiori","Creatura",{"Botanico":2,"Generico":1},"Se su terreno SOLO botanico, quel terreno produce 1 Botanico in piu'.",3,3,{},"Bestia"),
	C("Grande uomo verdura","Creatura",{"Botanico":1,"Generico":3},"Quando muore ottieni 5 vegetali.",4,5,{},"Bestia Vegetale"),
	C("Cavalier Arbusto","Creatura",{"Botanico":2,"Generico":1},"Puo' sacrificarsi per salvare una struttura. Solace 3 vegetali.",2,2,{},"Arbusto Guerriero"),
	C("Bombospino","Creatura",{"Botanico":1,"Generico":1},"Contiene 5 vegetali; oltre limite muore e li perdi.",1,4,{},"Bestia Arbusto"),
	C("Draghetto del frutteto","Creatura",{"Botanico":2,"Generico":2},"Mantenimento 1 vegetale. Terreno produce +1 Botanico.",2,2,{},"Bestia"),
	C("V.C. 34 Il Vagabondo","Creatura",{"Meccanico":3},"Attacco/vita si invertono in certe condizioni; diventa Rottami.",3,1,{},"Robot"),
	C("G.R. Imperfect Machine","Creatura",{"Meccanico":1,"Generico":1},"Upgrade 3 ingranaggi: Evolving Machine 0.1.",1,1,{},"Robot"),
	C("Ingegnere","Creatura",{"Meccanico":1},"Upgrade 5 ingranaggi con Rottami in Fonderia: Mk II.",0,1,{},"Ingegnere"),
	C("Semitrappola","Magia trappola",{"Botanico":3},"Attaccante subisce danni pari alla sua vita. Rinvigorisci.",0,0),
	C("Confinamento","Magia trappola",{"Generico":2},"Creatura attaccante sospesa per 3 turni.",0,0),
	C("Rosario","Magia rapida",{"Luce":1},"Una creatura bersaglio riceve +2 vita.",0,0),
	C("Olio per guarnizioni","Magia rapida",{"Meccanico":1,"Generico":2},"Ripara struttura difensiva o Robot +1/+1 doppio colpo.",0,0),
	C("Sacca di Poter","Magia rapida",{"Botanico":3},"Rigenera una creatura; +2 vegetali: due.",0,0),
	C("Florealizzazione","Magia normale",{"Botanico":3},"Creatura bersaglio diventa Fiore di pietra 1/1.",0,0),
	C("Aggrovigliare","Magia normale",{"Botanico":2},"Sospendi una creatura per due turni.",0,0),
	C("Parassita del maiale","Magia normale",{"Botanico":1},"Creatura infetta: -1 vita a turno; espandi per 3 vegetali.",0,0),
	C("Ripristino del Paesaggio","Magia normale",{"Generico":3},"Uno slot terreno torna allo stato del turno precedente.",0,0),
	C("Carnificazione","Magia normale",{"Generico":4},"Tutte le creature diventano Poltiglia di carne 2/1 senza effetti.",0,0),
	C("Lilla oscuro","Magia oggetto",{"Botanico":4},"Germoglia: strutture +1 difesa, poi 2, poi 4. Rinvigorisci.",0,0),
	C("Cubo convertitore verde","Magia oggetto",{"Botanico":1,"Generico":1},"Converti 4 vegetali in 1 mana Botanico.",0,0),
	]

func identity(card):
	var ids=[]
	for k in card.cost.keys():
		if k!="Generico": ids.append(k)
	if card.kind=="Terreno":
		for k in card.prod.keys(): if not ids.has(k): ids.append(k)
	if ids.is_empty(): ids=["Generico"]
	return ids

func mat(c, rough=0.8):
	var m=StandardMaterial3D.new(); m.albedo_color=c; m.roughness=rough; return m

func box(parent,pos,size,c,rot=Vector3.ZERO):
	var n=MeshInstance3D.new(); var mesh=BoxMesh.new(); mesh.size=size; n.mesh=mesh
	n.position=pos; n.rotation=rot; n.material_override=mat(c); parent.add_child(n); return n

func sphere(parent,pos,r,c,scale_v=Vector3.ONE):
	var n=MeshInstance3D.new(); var mesh=SphereMesh.new(); mesh.radius=r; mesh.height=r*2; n.mesh=mesh
	n.position=pos; n.scale=scale_v; n.material_override=mat(c); parent.add_child(n); return n

func cyl(parent,pos,r,h,c):
	var n=MeshInstance3D.new(); var mesh=CylinderMesh.new(); mesh.top_radius=r; mesh.bottom_radius=r; mesh.height=h; n.mesh=mesh
	n.position=pos; n.material_override=mat(c); parent.add_child(n); return n

func cone(parent,pos,r,h,c):
	var n=MeshInstance3D.new(); var mesh=CylinderMesh.new(); mesh.top_radius=0.02; mesh.bottom_radius=r; mesh.height=h; n.mesh=mesh
	n.position=pos; n.material_override=mat(c); parent.add_child(n); return n

func label3d(parent,pos,text,size=64,c=Color.WHITE):
	var l=Label3D.new(); l.text=text; l.font_size=size; l.modulate=c; l.outline_size=12; l.position=pos; l.billboard=BaseMaterial3D.BILLBOARD_ENABLED; parent.add_child(l); return l

func _ready():
	rng.randomize()
	screenshot_mode = OS.get_cmdline_user_args().has("--screenshot")
	build_world(); build_deck(); build_ui(); new_game()
	if screenshot_mode:
		await get_tree().create_timer(1.2).timeout
		var img=get_viewport().get_texture().get_image()
		img.save_png("/tmp/paesaggio-v2-screenshot.png")
		print("SCREENSHOT_SAVED ", img.get_size())
		get_tree().quit()

func build_world():
	var sun=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-50,-30,0); sun.shadow_enabled=true; add_child(sun)
	var env=WorldEnvironment.new(); var e=Environment.new(); e.background_mode=Environment.BG_COLOR; e.background_color=Color(0.55,0.78,0.95); e.ambient_light_energy=0.35; env.environment=e; add_child(env)
	cam=Camera3D.new(); cam.position=Vector3(0,15.5,17.5); cam.fov=58; add_child(cam); cam.look_at(Vector3(0,0,-0.8))
	box(self,Vector3(0,-0.35,0),Vector3(34,0.4,19),Color(0.32,0.55,0.3))
	# distant hills + river, no dead sides
	for i in 9:
		var hill=sphere(self,Vector3(-16+i*4,-0.4,-11),2.8,Color(0.28,0.52,0.34),Vector3(1.4,0.75,0.8))
	box(self,Vector3(0,0.02,0),Vector3(34,0.12,1.5),Color(0.35,0.65,0.9))
	for side in 2:
		for lane in 3:
			var z = 4.1 if side==0 else -4.1
			var g=box(self,Vector3(-8.6+lane*8.6,0,z),Vector3(8.0,0.25,6.4),Color(0.42,0.72,0.36))
			g.set_meta("lane_ground",true)
			for i in 22:
				var tuft=cone(self,lane_pos(side,lane)+Vector3(rng.randf_range(-3.7,3.7),0.35,rng.randf_range(-2.8,2.8)),0.16,0.55,Color(0.3,0.68,0.32))
				animated.append({"node":tuft,"base":tuft.position,"speed":1.7,"phase":i*0.6,"sway":0.05})

func build_deck():
	deck_node=Node3D.new(); deck_node.position=Vector3(14.2,0.15,6.0); deck_node.rotation.y=0.35; add_child(deck_node)
	for i in 14:
		var c=box(deck_node,Vector3(0,0.06+i*0.055,0),Vector3(1.55,0.05,2.2),Color(0.92,0.88,0.8))
	var top=MeshInstance3D.new(); var pm=PlaneMesh.new(); pm.size=Vector2(1.55,2.2); top.mesh=pm
	top.position=Vector3(0,0.86,0); top.rotation_degrees=Vector3(0,0,0)
	var tm=StandardMaterial3D.new(); tm.albedo_texture=load("res://assets/retro.jpg"); top.material_override=tm
	deck_node.add_child(top)
	label3d(deck_node,Vector3(0,1.5,0),"MAZZO",44)
	animated.append({"node":deck_node,"base":deck_node.position,"speed":1.1,"phase":0,"sway":0.05})

func lane_pos(side,lane): return Vector3(-8.6+lane*8.6, 0.15, 4.1 if side==0 else -4.1)

func decorate_terrain(node, card):
	# lane transformation, animated coherent decoration
	var name=card.name
	var ground_c=Color(0.45,0.8,0.35)
	if name.contains("Caverna") or name.contains("Purghe"): ground_c=Color(0.45,0.42,0.4)
	elif name.contains("Luria") or name.contains("Rovine"): ground_c=Color(0.95,0.85,0.55)
	elif name.contains("Yorkweather") or name.contains("Centrale") or name.contains("Big EB"): ground_c=Color(0.55,0.58,0.62)
	elif name.contains("Campo") or name.contains("Campi"): ground_c=Color(0.75,0.65,0.3)
	elif name.contains("Mercato"): ground_c=Color(0.85,0.7,0.45)
	box(node,Vector3(0,0.02,0),Vector3(8.0,0.28,6.4),ground_c)
	# path + fence posts, elaborate lane dressing
	box(node,Vector3(0,0.18,0),Vector3(1.1,0.08,6.2),Color(0.82,0.72,0.52))
	for i in 9:
		cyl(node,Vector3(-3.7+i*0.92,0.45,2.95),0.06,0.65,Color(0.5,0.35,0.2))
		cyl(node,Vector3(-3.7+i*0.92,0.45,-2.95),0.06,0.65,Color(0.5,0.35,0.2))
	if name.contains("Praterie") or name.contains("Promontorio") or name.contains("Foresta") or name.contains("Giardini"):
		for i in 5:
			var x=-2.2+i*1.1; var tree=Node3D.new(); tree.position=Vector3(x,0,-1.9+(i%2)*0.5); node.add_child(tree)
			cyl(tree,Vector3(0,0.55,0),0.12,1.1,Color(0.45,0.3,0.18))
			sphere(tree,Vector3(0,1.45,0),0.65,Color(0.25,0.65,0.3))
			animated.append({"node":tree,"base":tree.position,"speed":1.2+i*0.2,"phase":i,"sway":0.06})
		for i in 26:
			var f=sphere(node,Vector3(rng.randf_range(-2.5,2.5),0.28,rng.randf_range(-2.2,2.2)),0.09,[Color(1,0.5,0.6),Color(1,0.9,0.3),Color.WHITE][i%3])
			animated.append({"node":f,"base":f.position,"speed":2.0,"phase":i*0.7,"sway":0.05})
		for i in 3:
			var cl=Node3D.new(); cl.position=Vector3(-2+i*2,3.2,-1.5); node.add_child(cl)
			sphere(cl,Vector3.ZERO,0.55,Color.WHITE,Vector3(1.6,0.55,0.8)); sphere(cl,Vector3(0.6,0.1,0),0.4,Color.WHITE)
			animated.append({"node":cl,"base":cl.position,"speed":0.35,"phase":i*2.0,"sway":0.5})
	elif name.contains("Campo") or name.contains("Campi"):
		for i in 7:
			box(node,Vector3(-2.4+i*0.8,0.22,0),Vector3(0.45,0.18,4.6),Color(0.55,0.4,0.22) if i%2==0 else Color(0.85,0.75,0.35))
			var w=cone(node,Vector3(-2.4+i*0.8,0.75,-1.5),0.22,0.9,Color(0.95,0.8,0.3))
			animated.append({"node":w,"base":w.position,"speed":1.6,"phase":i,"sway":0.08})
	elif name.contains("Caverna") or name.contains("Purghe") or name.contains("Rovine"):
		for i in 6:
			var r=sphere(node,Vector3(-2.3+i*0.95,0.55,-1.8),0.75,Color(0.5,0.48,0.45),Vector3(1,1.25,0.8))
			r.rotation.z=rng.randf_range(-0.3,0.3)
		sphere(node,Vector3(0,0.75,-1.6),0.85,Color(0.12,0.1,0.1),Vector3(1.1,1.0,0.45))
	elif name.contains("Yorkweather") or name.contains("Centrale") or name.contains("Big EB") or name.contains("Luria"):
		for i in 5:
			var h=1.0+ (i%3)*0.55
			box(node,Vector3(-2.2+i*1.1,h/2,-1.9),Vector3(0.85,h,0.85),Color(0.85,0.8,0.7) if name.contains("Luria") else Color(0.6,0.62,0.68))
			cone(node,Vector3(-2.2+i*1.1,h+0.3,-1.9),0.65,0.6,Color(0.8,0.35,0.25) if name.contains("Luria") else Color(0.35,0.35,0.4))
		var lamp=sphere(node,Vector3(2.2,1.8,1.8),0.28,Color(1,0.9,0.4))
		animated.append({"node":lamp,"base":lamp.position,"speed":2.2,"phase":0,"sway":0.12})
	else:
		for i in 8:
			var s=sphere(node,Vector3(rng.randf_range(-2.4,2.4),0.4,rng.randf_range(-2,2)),0.28,EL_COLORS[identity(card)[0]])
			animated.append({"node":s,"base":s.position,"speed":1.5,"phase":i,"sway":0.1})

func build_creature_node(card):
	var n=Node3D.new(); var ids=identity(card); var main_c=EL_COLORS[ids[0]]
	if card.name.contains("Maiale"):
		sphere(n,Vector3(0,0.65,0),0.62,Color(0.95,0.6,0.68),Vector3(1.25,0.85,0.9))
		sphere(n,Vector3(0.75,0.75,0),0.42,Color(0.95,0.6,0.68))
		cyl(n,Vector3(1.12,0.72,0),0.2,0.22,Color(0.95,0.55,0.62)).rotation.z=PI/2
		cone(n,Vector3(0.55,1.18,0.25),0.16,0.35,Color(0.95,0.55,0.62)); cone(n,Vector3(0.55,1.18,-0.25),0.16,0.35,Color(0.95,0.55,0.62))
		for dx in [-0.45,0.45]: for dz in [-0.3,0.3]: cyl(n,Vector3(dx,0.22,dz),0.11,0.45,Color(0.95,0.6,0.68))
	elif card.subtype.contains("Robot") or card.subtype.contains("Ingegnere"):
		box(n,Vector3(0,0.85,0),Vector3(0.85,1.0,0.65),Color(0.65,0.7,0.78))
		box(n,Vector3(0,1.65,0),Vector3(0.65,0.55,0.6),Color(0.75,0.8,0.88))
		sphere(n,Vector3(0.18,1.7,0.32),0.09,Color(0.2,0.9,1)); sphere(n,Vector3(-0.18,1.7,0.32),0.09,Color(0.2,0.9,1))
		cyl(n,Vector3(0,2.15,0),0.04,0.45,Color(0.4,0.4,0.45)); sphere(n,Vector3(0,2.42,0),0.12,Color(1,0.4,0.3))
		box(n,Vector3(0.62,0.9,0),Vector3(0.25,0.85,0.25),Color(0.55,0.6,0.68)); box(n,Vector3(-0.62,0.9,0),Vector3(0.25,0.85,0.25),Color(0.55,0.6,0.68))
	elif card.subtype.contains("Vegetale") or card.name.contains("verdura") or card.name.contains("Arbusto"):
		cyl(n,Vector3(0,0.65,0),0.16,1.3,Color(0.35,0.65,0.3))
		sphere(n,Vector3(0,1.55,0),0.55,Color(0.4,0.8,0.35))
		for i in 6:
			var a=i*PI/3; sphere(n,Vector3(cos(a)*0.55,1.85,sin(a)*0.55),0.2,Color(1,0.65,0.75))
		sphere(n,Vector3(0.18,1.6,0.48),0.08,Color.BLACK); sphere(n,Vector3(-0.18,1.6,0.48),0.08,Color.BLACK)
	else:
		# humanoid / beast soft 3d
		var cap=MeshInstance3D.new(); var cm=CapsuleMesh.new(); cm.radius=0.42; cm.height=1.35; cap.mesh=cm; cap.position=Vector3(0,0.95,0); cap.material_override=mat(main_c.lightened(0.25)); n.add_child(cap)
		sphere(n,Vector3(0,1.85,0),0.38,Color(0.96,0.8,0.65))
		cone(n,Vector3(0,2.35,0),0.45,0.65,main_c)
		sphere(n,Vector3(0.14,1.9,0.34),0.06,Color.BLACK); sphere(n,Vector3(-0.14,1.9,0.34),0.06,Color.BLACK)
	label3d(n,Vector3(0,2.75,0),card.name,42)
	var stat=label3d(n,Vector3(0,0.18,0.85),"%d / %d"%[card.atk,card.hp],64,Color(1,0.95,0.6))
	n.set_meta("stat_label",stat)
	animated.append({"node":n,"base":Vector3.ZERO,"speed":1.8,"phase":rng.randf()*6,"sway":0.07,"bob_only":true})
	return n

func build_structure_node(card):
	var n=Node3D.new()
	if card.name.contains("Granaio") or card.name.contains("Casa"):
		box(n,Vector3(0,0.75,0),Vector3(1.7,1.5,1.4),Color(0.75,0.45,0.3))
		var roof=box(n,Vector3(0,1.75,0),Vector3(1.95,0.28,1.65),Color(0.55,0.25,0.18)); roof.rotation.z=0.0
		box(n,Vector3(0,0.65,0.73),Vector3(0.7,1.15,0.08),Color(0.4,0.25,0.15))
		var flag=box(n,Vector3(0.45,2.25,0),Vector3(0.8,0.35,0.05),Color(0.9,0.75,0.25))
		animated.append({"node":flag,"base":flag.position,"speed":3.0,"phase":0,"sway":0.12})
	elif card.name.contains("Serra") or card.name.contains("Sede"):
		var glass=box(n,Vector3(0,0.85,0),Vector3(1.8,1.7,1.5),Color(0.65,0.95,0.85))
		glass.material_override.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; glass.material_override.albedo_color.a=0.45
		sphere(n,Vector3(0,0.65,0),0.55,Color(0.3,0.8,0.35))
		animated.append({"node":glass,"base":glass.position,"speed":1.4,"phase":0,"sway":0.04})
	elif card.name.contains("Fonderia") or card.name.contains("Raffinamento") or card.name.contains("Falciatore"):
		box(n,Vector3(0,0.7,0),Vector3(1.8,1.4,1.4),Color(0.55,0.58,0.65))
		cyl(n,Vector3(0.55,1.85,-0.3),0.28,1.1,Color(0.4,0.4,0.45))
		var smoke=sphere(n,Vector3(0.55,2.65,-0.3),0.35,Color(0.9,0.9,0.92),Vector3(1,0.7,1))
		animated.append({"node":smoke,"base":smoke.position,"speed":0.9,"phase":0,"sway":0.25})
	else:
		cyl(n,Vector3(0,1.0,0),0.75,2.0,Color(0.85,0.8,0.7))
		cone(n,Vector3(0,2.45,0),1.0,1.0,Color(0.6,0.3,0.25))
		box(n,Vector3(0,0.65,0.72),Vector3(0.55,1.1,0.08),Color(0.35,0.22,0.14))
	label3d(n,Vector3(0,3.0,0),card.name,40)
	return n

func _process(delta):
	var t=Time.get_ticks_msec()/1000.0
	for a in animated:
		if not is_instance_valid(a.node): continue
		if a.get("bob_only",false):
			a.node.position.y = a.base.y + sin(t*a.speed+a.phase)*a.sway
		else:
			a.node.position = a.base + Vector3(sin(t*a.speed+a.phase)*a.sway, sin(t*a.speed*1.3+a.phase)*a.sway*0.5, 0)
			a.node.rotation.z = sin(t*a.speed+a.phase)*0.04

func make_deck():
	var pool=card_pool(); var deck=[]
	for c in pool:
		var copies=1
		if c.kind=="Creatura": copies=2
		if c.kind.begins_with("Magia"): copies=1
		for i in copies: deck.append(c.duplicate(true))
	deck.shuffle(); return deck.slice(0,40)

func new_player():
	return {"life":25,"deck":make_deck(),"hand":[],"mana":{},"vegetali":0,"ingranaggi":0,"lanes":[null,null,null]}

func new_game():
	players=[new_player(),new_player()]
	for side in 2:
		# starting terrain chosen: player Praterie for demo/choice via log, AI Yorkweather
		var start_name = "Praterie" if side==0 else "Yorkweather City"
		for c in card_pool():
			if c.name==start_name: place_terrain(side,0,c,true)
		draw_cards(side,5)
		ensure_terrain_in_hand(side)
	# demo pieces so board is alive immediately (Leonardo cards)
	spawn_creature(0,0,find_card("Maiale"),true)
	spawn_structure(0,0,find_card("Granaio"),true)
	spawn_creature(1,0,find_card("Ingegnere"),true)
	log_msg("Terreno iniziale scelto: Praterie. Clicca una carta in mano, poi una lane. Trascina Maiale nel Granaio per coprirlo.")
	refresh_ui()

func find_card(n):
	for c in card_pool(): if c.name==n: return c.duplicate(true)
	return null

func draw_cards(side,n):
	for i in n:
		if players[side].deck.is_empty(): players[side].life-=1; log_msg("Mazzo finito: -1 vita")
		else: players[side].hand.append(players[side].deck.pop_back())

func ensure_terrain_in_hand(side):
	for c in players[side].hand: if c.kind=="Terreno": return
	for i in players[side].deck.size():
		if players[side].deck[i].kind=="Terreno":
			var t=players[side].deck[i]; players[side].deck[i]=players[side].hand[0]; players[side].hand[0]=t; return

func place_terrain(side,lane,card,free=false):
	var old=players[side].lanes[lane]
	if old and is_instance_valid(old.node): old.node.queue_free()
	var node=Node3D.new(); node.position=lane_pos(side,lane); add_child(node)
	decorate_terrain(node,card)
	label3d(node,Vector3(0,3.6,0),card.name,46)
	var st={"card":card,"node":node,"age":0 if not free else 1,"structures":[],"creatures":[],"trap":null}
	players[side].lanes[lane]=st
	pickables.append({"node":node,"kind":"Terreno","side":side,"lane":lane,"ref":st})
	# pop-in animation
	node.scale=Vector3(0.2,0.2,0.2)
	var tw=create_tween(); tw.tween_property(node,"scale",Vector3.ONE,0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return st

func spawn_structure(side,lane,card,free=false):
	var st=players[side].lanes[lane]; if not st: return null
	if st.structures.size()>=st.card.slots: log_msg("Nessuno slot struttura libero"); return null
	var node=build_structure_node(card)
	node.position=lane_pos(side,lane)+Vector3(-2.6+st.structures.size()*2.4,0.15,-1.7 if side==0 else 1.7)
	add_child(node)
	var s={"card":card,"node":node,"hits":0,"max_hits":3 if card.defensive else 2,"covered":[]}
	st.structures.append(s); pickables.append({"node":node,"kind":"Struttura","side":side,"lane":lane,"ref":s})
	node.scale=Vector3(0.3,0.3,0.3); var tw=create_tween(); tw.tween_property(node,"scale",Vector3(1.3,1.3,1.3),0.45).set_trans(Tween.TRANS_BACK)
	return s

func spawn_creature(side,lane,card,free=false):
	var st=players[side].lanes[lane]; if not st: log_msg("Serve un terreno in quella lane"); return null
	var ids=identity(card); var ok=false
	for id in ids: if st.card.prod.has(id) or id=="Generico": ok=true
	if not ok: log_msg("Identita' di mana non compresa nel terreno"); return null
	var node=build_creature_node(card)
	var idx=st.creatures.size()
	node.position=lane_pos(side,lane)+Vector3(-1.8+idx*1.7,0.15,0.7 if side==0 else -0.7)
	add_child(node)
	var cr={"card":card,"node":node,"hp":card.hp,"atk":card.atk,"sick":not free,"covered_by":null,"attacked":false,"side":side,"lane":lane}
	st.creatures.append(cr); pickables.append({"node":node,"kind":"Creatura","side":side,"lane":lane,"ref":cr})
	node.scale=Vector3(0.3,0.3,0.3); var tw=create_tween(); tw.tween_property(node,"scale",Vector3(1.3,1.3,1.3),0.45).set_trans(Tween.TRANS_BACK)
	return cr

func can_pay(side,cost):
	var generic=cost.get("Generico",0); var pool=players[side].mana.duplicate()
	for k in cost.keys():
		if k=="Generico": continue
		if pool.get(k,0)<cost[k]: return false
		pool[k]-=cost[k]
	var total=0; for k in pool.keys(): total+=pool[k]
	return total>=generic

func pay(side,cost):
	for k in cost.keys():
		if k=="Generico": continue
		players[side].mana[k]-=cost[k]
	var generic=cost.get("Generico",0)
	for k in players[side].mana.keys():
		var take=min(generic,players[side].mana[k]); players[side].mana[k]-=take; generic-=take
		if generic<=0: break

func capacity(side,res):
	var cap=0
	for lane in players[side].lanes:
		if not lane: continue
		for s in lane.structures: if s.card.name=="Sede del seme" and res=="vegetali": cap+=10
		for cr in lane.creatures: if cr.card.name=="Bombospino" and res=="vegetali": cap+=5
	return cap

func gain_res(side,res,n):
	var cap=capacity(side,res)
	players[side][res]=min(cap,players[side][res]+n)
	if cap==0 and n>0: log_msg("Nessun contenitore: %s persi (capacita' base 0)"%res)

func slugify(n):
	var out=""
	for ch in n.to_lower():
		out += ch if (ch>="a" and ch<="z") or (ch>="0" and ch<="9") else "_"
	while out.contains("__"): out=out.replace("__","_")
	return out.strip_edges(true,true).trim_prefix("_").trim_suffix("_")

func card_texture(card):
	var path="res://assets/cards/"+slugify(card.name)+".png"
	if ResourceLoader.exists(path): return load(path)
	return load("res://assets/retro.jpg")

func floating_label(pos,size=30):
	var l=Label.new(); l.position=pos; l.add_theme_font_size_override("font_size",size)
	l.add_theme_color_override("font_color",Color.WHITE)
	l.add_theme_color_override("font_shadow_color",Color(0,0,0,0.85))
	l.add_theme_constant_override("shadow_offset_x",3); l.add_theme_constant_override("shadow_offset_y",3)
	ui.add_child(l); return l

func build_ui():
	ui=CanvasLayer.new(); add_child(ui)
	life_label=floating_label(Vector2(28,16),36)
	phase_label=floating_label(Vector2(1280,14),38)
	mana_label=floating_label(Vector2(28,64),29)
	log_label=floating_label(Vector2(1430,110),21)
	log_label.size=Vector2(460,430); log_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	hand_layer=Control.new(); hand_layer.set_anchors_preset(Control.PRESET_FULL_RECT); hand_layer.mouse_filter=Control.MOUSE_FILTER_IGNORE; ui.add_child(hand_layer)
	var btn=Button.new(); btn.text="AVANTI FASE ▶"; btn.position=Vector2(1600,920); btn.size=Vector2(290,84)
	btn.add_theme_font_size_override("font_size",32)
	var bs=StyleBoxFlat.new(); bs.bg_color=Color(0.16,0.42,0.22,0.92); bs.corner_radius_top_left=42; bs.corner_radius_top_right=42; bs.corner_radius_bottom_left=42; bs.corner_radius_bottom_right=42
	btn.add_theme_stylebox_override("normal",bs); btn.add_theme_stylebox_override("hover",bs); btn.add_theme_stylebox_override("pressed",bs)
	btn.pressed.connect(advance_phase); ui.add_child(btn)
	card_view=TextureRect.new(); card_view.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; card_view.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
	card_view.position=Vector2(24,132); card_view.size=Vector2(330,464); card_view.pivot_offset=Vector2(165,232)
	card_view.mouse_filter=Control.MOUSE_FILTER_STOP
	card_view.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.pressed: hide_card())
	ui.add_child(card_view)
	show_card(find_card("Praterie"))

func hide_card():
	if card_view:
		var tw=create_tween(); tw.tween_property(card_view,"scale",Vector2(0.01,0.01),0.22)
		tw.tween_callback(func(): card_view.visible=false)

func log_msg(s):
	if log_label: log_label.text = s+"\n\n"+log_label.text.left(650)

func cost_pips(card):
	var out=""
	for k in card.cost.keys():
		for i in card.cost[k]: out+="●" if k!="Generico" else "○"
	return out if out!="" else "-"

func show_card(card):
	if not card or not card_view: return
	card_view.texture=card_texture(card); card_view.visible=true
	card_view.scale=Vector2(0.55,0.55); card_view.rotation_degrees=-7
	var tw=create_tween(); tw.set_parallel(true)
	tw.tween_property(card_view,"scale",Vector2.ONE,0.38).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(card_view,"rotation_degrees",-2.0,0.38)

func refresh_ui():
	if not life_label: return
	life_label.text="♥ Tu %d    ♥ Avversario %d    TURNO DI: %s (turno %d)"%[players[0].life,players[1].life,"TE" if turn_owner==0 else "IA",turn_num]
	phase_label.text="Fase: "+PHASES[phase_idx]
	var m="MANA: "
	for k in EL_COLORS.keys(): if players[0].mana.get(k,0)>0: m+="%s %d  "%[k,players[0].mana[k]]
	m+="| Vegetali %d/%d Ingranaggi %d | Spostamenti %d"%[players[0].vegetali,capacity(0,"vegetali"),players[0].ingranaggi,moves_left]
	mana_label.text=m
	for ch in hand_layer.get_children(): ch.queue_free()
	var n=players[0].hand.size()
	for i in n:
		var c=players[0].hand[i]; var tr=TextureRect.new()
		tr.texture=card_texture(c); tr.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT
		tr.size=Vector2(190,267); tr.pivot_offset=Vector2(95,267)
		var spread=(i-(n-1)/2.0)
		tr.position=Vector2(960+spread*158-95, 1080-238+abs(spread)*14)
		tr.rotation_degrees=spread*5
		tr.mouse_filter=Control.MOUSE_FILTER_STOP
		var idx=i; var base_pos=tr.position
		tr.mouse_entered.connect(func():
			tr.z_index=50; var tw=create_tween(); tw.set_parallel(true)
			tw.tween_property(tr,"position",base_pos+Vector2(0,-95),0.18)
			tw.tween_property(tr,"scale",Vector2(1.28,1.28),0.18)
			tw.tween_property(tr,"rotation_degrees",0.0,0.18)
			show_card(c))
		tr.mouse_exited.connect(func():
			tr.z_index=0; var tw=create_tween(); tw.set_parallel(true)
			tw.tween_property(tr,"position",base_pos,0.18)
			tw.tween_property(tr,"scale",Vector2.ONE,0.18)
			tw.tween_property(tr,"rotation_degrees",spread*5,0.18))
		tr.gui_input.connect(func(ev):
			if ev is InputEventMouseButton and ev.pressed:
				selected_hand=idx; show_card(players[0].hand[idx]); log_msg("Selezionata %s: clicca una tua lane"%c.name))
		hand_layer.add_child(tr)
	if players[0].life<=0 or players[1].life<=0:
		game_over=true; phase_label.text="VITTORIA!" if players[1].life<=0 else "SCONFITTA"

func play_selected_on_lane(lane):
	if selected_hand<0 or selected_hand>=players[0].hand.size(): return
	var card=players[0].hand[selected_hand]
	if not (phase_idx in [5,7]) and card.kind!="Magia rapida":
		log_msg("Puoi giocare carte in Fase principale/secondaria"); return
	if not can_pay(0,card.cost): log_msg("Mana insufficiente per "+card.name); return
	var done=false
	if card.kind=="Terreno":
		var st=players[0].lanes[lane]
		if st and (not st.creatures.is_empty() or not st.structures.is_empty()): log_msg("Lane occupata: terreno non sostituibile"); return
		place_terrain(0,lane,card); done=true
	elif card.kind=="Struttura":
		done = spawn_structure(0,lane,card)!=null
	elif card.kind=="Creatura":
		done = spawn_creature(0,lane,card)!=null
	elif card.kind=="Magia trappola":
		var st=players[0].lanes[lane]
		if st and st.trap==null:
			st.trap=card; var n=box(self,lane_pos(0,lane)+Vector3(2.2,0.5,1.8),Vector3(0.9,0.12,1.3),Color(0.15,0.12,0.2)); n.rotation.y=0.4; done=true
		else: log_msg("Massimo 1 trappola per terreno")
	elif card.kind.begins_with("Magia"):
		done=true; resolve_magic(0,card,lane)
	if done:
		pay(0,card.cost); players[0].hand.remove_at(selected_hand); selected_hand=-1
		log_msg("Giocata "+card.name); refresh_ui()

func resolve_magic(side,card,lane):
	var enemy=1-side
	if card.name=="Rosario":
		var st=players[side].lanes[lane]
		if st and not st.creatures.is_empty(): st.creatures[0].hp+=2; update_stat(st.creatures[0])
	elif card.name=="Carnificazione":
		for s in 2: for l in players[s].lanes: if l: for cr in l.creatures: cr.atk=2; cr.hp=1; update_stat(cr)
	elif card.name=="Aggrovigliare" or card.name=="Florealizzazione":
		var st=players[enemy].lanes[lane]
		if st and not st.creatures.is_empty():
			var cr=st.creatures[0]
			if card.name=="Florealizzazione": cr.atk=1; cr.hp=1
			else: cr.sick=true
			update_stat(cr)
	elif card.name=="Parassita del maiale":
		var st=players[enemy].lanes[lane]
		if st and not st.creatures.is_empty(): st.creatures[0].hp-=1; check_deaths()
	log_msg("Magia risolta: "+card.name)

func update_stat(cr):
	var l=cr.node.get_meta("stat_label"); if l: l.text="%d / %d"%[cr.atk,cr.hp]

func check_deaths():
	for side in 2:
		for lane in players[side].lanes:
			if not lane: continue
			for cr in lane.creatures.duplicate():
				if cr.hp<=0:
					if cr.card.name=="Grande uomo verdura": gain_res(side,"vegetali",5)
					lane.creatures.erase(cr); cr.node.queue_free(); log_msg(cr.card.name+" va al cimitero")
			for s in lane.structures.duplicate():
				if s.hits>=s.max_hits:
					lane.structures.erase(s); s.node.queue_free(); log_msg(s.card.name+" distrutta")
	refresh_ui()

func attack_lane(cr,lane):
	if cr.sick: log_msg("Malessere da evocazione"); return
	if cr.attacked: log_msg("Ha gia' attaccato"); return
	if cr.covered_by: log_msg("Creatura coperta non attacca"); return
	cr.attacked=true
	var start=cr.node.position
	var target=lane_pos(1,lane)+Vector3(0,0.4,0)
	var tw=create_tween()
	tw.tween_property(cr.node,"position",target,0.38).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func(): resolve_attack(cr,lane))
	tw.tween_property(cr.node,"position",start,0.38).set_trans(Tween.TRANS_QUAD)

func resolve_attack(cr,lane):
	var st=players[1].lanes[lane]
	# trap trigger, cannot respond with quick magic
	if st and st.trap:
		log_msg("Trappola rivelata: "+st.trap.name+" (niente Magie rapide in risposta)")
		if st.trap.name=="Semitrappola": cr.hp-=cr.hp
		else: cr.sick=true
		st.trap=null; check_deaths(); return
	var defenders=[]
	if st:
		for d in st.creatures: if not d.covered_by: defenders.append(d)
	if defenders.is_empty():
		players[1].life-=cr.atk; log_msg("%s colpisce direttamente per %d"%[cr.card.name,cr.atk])
	else:
		var d=defenders[0]; d.hp-=cr.atk; cr.hp-=d.atk
		log_msg("%s attacca %s: danno reciproco"%[cr.card.name,d.card.name])
		update_stat(d); update_stat(cr)
	check_deaths(); refresh_ui()

func advance_phase():
	if game_over: return
	if turn_owner==1: return
	phase_idx+=1
	if phase_idx>=PHASES.size():
		end_turn(); return
	run_phase(0)
	refresh_ui()

func run_phase(side):
	var ph=PHASES[phase_idx]
	log_msg("Fase: "+ph)
	if ph=="Pesca": draw_cards(side,1)
	elif ph=="Effetti continuativi":
		for lane in players[side].lanes:
			if lane:
				for cr in lane.creatures:
					if cr.card.name=="Agricoltore solitario" and cr.covered_by: gain_res(side,"vegetali",1)
				for s in lane.structures:
					if s.card.name=="Fonderia BioTech": gain_res(side,"ingranaggi",1)
	elif ph=="Produzioni":
		for lane in players[side].lanes:
			if lane and lane.age>0:
				for k in lane.card.prod.keys(): players[side].mana[k]=players[side].mana.get(k,0)+lane.card.prod[k]
				if lane.card.name=="Campo agricolo":
					for cr in lane.creatures: if cr.card.subtype.contains("Agricoltore"): gain_res(side,"vegetali",1)
	elif ph=="Principale": moves_left=1
	elif ph=="Finale": pass

func end_turn():
	players[turn_owner].mana.clear() # mana burns
	for lane in players[turn_owner].lanes:
		if lane: lane.age+=1
	turn_owner=1-turn_owner; phase_idx=0
	if turn_owner==0:
		turn_num+=1
		for lane in players[0].lanes: if lane: for cr in lane.creatures: cr.sick=false; cr.attacked=false
		run_phase(0); refresh_ui()
	else:
		refresh_ui(); await get_tree().create_timer(0.7).timeout; ai_turn()

func ai_turn():
	# simple AI through phases
	for i in 5:
		phase_idx=i; run_phase(1); refresh_ui(); await get_tree().create_timer(0.35).timeout
	phase_idx=5; run_phase(1)
	# play terrain if empty lane
	for i in players[1].hand.size():
		var c=players[1].hand[i]
		if c.kind=="Terreno":
			for lane in 3:
				if players[1].lanes[lane]==null:
					place_terrain(1,lane,c); players[1].hand.remove_at(i); break
			break
	# play affordable creatures/structures
	var played=true
	while played:
		played=false
		for i in players[1].hand.size():
			var c=players[1].hand[i]
			if can_pay(1,c.cost) and (c.kind=="Creatura" or c.kind=="Struttura"):
				for lane in 3:
					var ok=false
					if c.kind=="Creatura": ok=spawn_creature(1,lane,c)!=null
					else: ok=spawn_structure(1,lane,c)!=null
					if ok:
						pay(1,c.cost); players[1].hand.remove_at(i); played=true; log_msg("IA gioca "+c.name); break
				if played: break
	refresh_ui(); await get_tree().create_timer(0.6).timeout
	phase_idx=6; log_msg("Fase: Combattimento IA")
	for lane in players[1].lanes:
		if lane:
			for cr in lane.creatures:
				if not cr.sick and not cr.covered_by:
					cr.attacked=true
					var target_lane=cr.lane
					var st=players[0].lanes[target_lane]
					var defs=[]
					if st: for d in st.creatures: if not d.covered_by: defs.append(d)
					var start=cr.node.position
					var tw=create_tween(); tw.tween_property(cr.node,"position",lane_pos(0,target_lane)+Vector3(0,0.4,0),0.35)
					tw.tween_property(cr.node,"position",start,0.35)
					if defs.is_empty(): players[0].life-=cr.atk
					else: defs[0].hp-=cr.atk; cr.hp-=defs[0].atk; update_stat(defs[0]); update_stat(cr)
					await get_tree().create_timer(0.45).timeout
					check_deaths()
	for lane in players[1].lanes: if lane: for cr in lane.creatures: cr.sick=false; cr.attacked=false
	phase_idx=8; refresh_ui(); await get_tree().create_timer(0.4).timeout
	end_turn()

func pick_at(screen_pos):
	var best=null; var best_d=150.0
	for p in pickables:
		if not is_instance_valid(p.node): continue
		var sp=cam.unproject_position(p.node.global_position+Vector3(0,0.8,0))
		var d=sp.distance_to(screen_pos)
		if d<best_d: best_d=d; best=p
	return best

func lane_at(screen_pos):
	var best=-1; var best_d=1e9
	for side in 2:
		for lane in 3:
			var sp=cam.unproject_position(lane_pos(side,lane))
			var d=sp.distance_to(screen_pos)
			if d<best_d: best_d=d; best=lane*10+side
	return best

func _unhandled_input(event):
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		if event.pressed:
			drag_start=event.position; dragging=false
			var p=pick_at(event.position)
			if p and p.kind=="Creatura" and p.side==0:
				drag_creature=p.ref
			else:
				drag_creature=null
		else:
			if drag_creature and dragging:
				# drop: near own structure?
				var p=pick_at(event.position)
				if p and p.kind=="Struttura" and p.side==0 and moves_left>0:
					drag_creature.covered_by=p.ref; p.ref.covered.append(drag_creature)
					drag_creature.node.position=p.node.position+Vector3(0,0.25,0.9)
					drag_creature.node.scale=Vector3(0.72,0.72,0.72); moves_left-=1
					log_msg(drag_creature.card.name+" coperta in "+p.ref.card.name)
				else:
					var st=players[0].lanes[drag_creature.lane]
					var idx=st.creatures.find(drag_creature)
					drag_creature.node.position=lane_pos(0,drag_creature.lane)+Vector3(-1.8+idx*1.7,0.15,0.7)
				drag_creature=null; dragging=false; refresh_ui(); return
			handle_click(event.position)
	elif event is InputEventMouseMotion and drag_creature and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		if event.position.distance_to(drag_start)>18:
			dragging=true
			var from=cam.project_ray_origin(event.position); var dir=cam.project_ray_normal(event.position)
			if abs(dir.y)>0.001:
				var t=(0.6-from.y)/dir.y; var pos=from+dir*t
				drag_creature.node.position=Vector3(clamp(pos.x,-13,13),0.6,clamp(pos.z,-7.5,7.5))

func handle_click(pos):
	if turn_owner!=0 or game_over: return
	var p=pick_at(pos)
	if selected_hand>=0:
		var la=lane_at(pos); var lane=la/10; var side=la%10
		if side==0: play_selected_on_lane(lane); return
	if p:
		show_card(p.ref.card)
		if p.kind=="Creatura" and p.side==0 and phase_idx==6:
			selected_attacker=p.ref; log_msg("Attaccante: "+p.ref.card.name+". Clicca una lane avversaria")
			return
		if p.kind=="Struttura" and p.side==1 and selected_attacker and phase_idx==6:
			selected_attacker.attacked=true; p.ref.hits+=1
			log_msg("Colpo alla struttura %s (%d/%d)"%[p.ref.card.name,p.ref.hits,p.ref.max_hits])
			selected_attacker=null; check_deaths(); return
	if selected_attacker and phase_idx==6:
		var la=lane_at(pos); var lane=la/10; var side=la%10
		if side==1:
			attack_lane(selected_attacker,lane); selected_attacker=null
