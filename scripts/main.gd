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
var mat_cache = {}
var sfx_players=[]
var sfx_cache={}
var sfx_idx=0
var last_hover_sfx=0

func play_sfx(name,vol_db=-6.0):
	if screenshot_mode: return
	if not sfx_cache.has(name):
		var path="res://assets/sfx/"+name+".wav"
		if not ResourceLoader.exists(path): return
		sfx_cache[name]=load(path)
	if sfx_players.is_empty():
		for i in 10:
			var ap=AudioStreamPlayer.new(); ap.bus="Master"; add_child(ap); sfx_players.append(ap)
	var ap=sfx_players[sfx_idx]; sfx_idx=(sfx_idx+1)%sfx_players.size()
	ap.stream=sfx_cache[name]; ap.volume_db=vol_db; ap.pitch_scale=randf_range(0.985,1.015); ap.play()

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

var toon_shader=null
func mat(c, rough=0.72):
	var key="toon"+str(c)+":"+str(rough)
	if mat_cache.has(key): return mat_cache[key]
	if toon_shader==null:
		toon_shader=Shader.new()
		toon_shader.code="shader_type spatial; render_mode diffuse_toon, specular_toon; uniform vec4 albedo : source_color; uniform float rough = 0.72; void fragment(){ ALBEDO = albedo.rgb; ROUGHNESS = rough; SPECULAR = 0.32; float fres = pow(1.0 - dot(NORMAL, VIEW), 3.0); EMISSION = albedo.rgb * fres * 0.34; }"
	var m=ShaderMaterial.new(); m.shader=toon_shader
	m.set_shader_parameter("albedo",c); m.set_shader_parameter("rough",rough)
	mat_cache[key]=m; return m

var grass_shader=null
func grass_mat(c):
	var key="grass"+str(c)
	if mat_cache.has(key): return mat_cache[key]
	if grass_shader==null:
		grass_shader=Shader.new()
		grass_shader.code="shader_type spatial; render_mode diffuse_toon, specular_disabled, cull_disabled; uniform vec4 albedo : source_color; void vertex(){ float sway = sin(TIME*2.1 + VERTEX.x*1.7 + VERTEX.z*2.3) * 0.09 * max(VERTEX.y,0.0); VERTEX.x += sway; VERTEX.z += sway*0.55; } void fragment(){ ALBEDO = albedo.rgb; ROUGHNESS = 0.9; float fres = pow(1.0 - dot(NORMAL, VIEW), 2.0); EMISSION = albedo.rgb * fres * 0.22; }"
	var m=ShaderMaterial.new(); m.shader=grass_shader
	m.set_shader_parameter("albedo",c)
	mat_cache[key]=m; return m

func glow_mat(c, energy=1.6):
	var m=StandardMaterial3D.new(); m.albedo_color=c; m.emission_enabled=true
	m.emission=c; m.emission_energy_multiplier=energy; m.roughness=0.35; return m

func glass_mat(c):
	var m=StandardMaterial3D.new(); m.albedo_color=Color(c.r,c.g,c.b,0.38)
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; m.roughness=0.12; m.metallic=0.15; return m

var model_cache={}
func pbr_mat(name,tint=Color.WHITE,uv=6.0):
	var key=name+str(tint)+str(uv)
	if mat_cache.has(key): return mat_cache[key]
	var m=StandardMaterial3D.new()
	m.albedo_texture=load("res://assets/textures/"+name+"_color.jpg")
	m.albedo_color=tint
	m.normal_enabled=true; m.normal_texture=load("res://assets/textures/"+name+"_normal.jpg"); m.normal_scale=0.85
	m.roughness_texture=load("res://assets/textures/"+name+"_rough.jpg"); m.roughness=1.0
	m.uv1_scale=Vector3(uv,uv,uv); m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	mat_cache[key]=m; return m

func model(parent,file,pos,scale_v=1.0,rot_y=0.0):
	if not model_cache.has(file): model_cache[file]=load("res://assets/models/"+file)
	var inst=model_cache[file].instantiate()
	inst.position=pos; inst.rotation.y=rot_y
	inst.scale=Vector3.ONE*scale_v if scale_v is float else scale_v
	parent.add_child(inst)
	if not file.begins_with("pig") and not file.begins_with("robot"):
		for mi in inst.find_children("*","MeshInstance3D",true,false):
			for si in mi.mesh.get_surface_count():
				var src=mi.mesh.surface_get_material(si)
				if src is StandardMaterial3D:
					var mm=src.duplicate()
					mm.metallic=0.0; mm.roughness=0.88
					var c=mm.albedo_color
					if c.g>c.b and c.g>c.r: mm.albedo_color=Color(c.r*0.5,c.g*0.8,c.b*0.42,c.a)
					mi.set_surface_override_material(si,mm)
	var ap=inst.find_child("AnimationPlayer",true,false)
	if ap:
		for a in ap.get_animation_list():
			if a.to_lower().contains("idle"): ap.play(a); break
	return inst

func particles(parent,pos,color,count=42,spread=2.6,rise=1.1,size=0.055):
	var p=GPUParticles3D.new(); p.position=pos; p.amount=count; p.lifetime=3.4; p.preprocess=3.4
	var pm=ParticleProcessMaterial.new()
	pm.direction=Vector3(0,1,0); pm.spread=42.0; pm.initial_velocity_min=0.16; pm.initial_velocity_max=0.42
	pm.gravity=Vector3(0.05,rise*0.16,0); pm.scale_min=0.55; pm.scale_max=1.25
	pm.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents=Vector3(spread,0.25,spread*0.7)
	p.process_material=pm
	var q=QuadMesh.new(); q.size=Vector2(size,size)
	var m=StandardMaterial3D.new(); m.albedo_color=color; m.emission_enabled=true; m.emission=color; m.emission_energy_multiplier=1.35
	m.billboard_mode=BaseMaterial3D.BILLBOARD_PARTICLES; m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	q.material=m; p.draw_pass_1=q; parent.add_child(p); return p

func falling_particles(parent,pos,color,count=36,spread=3.2,size=0.07):
	var p=GPUParticles3D.new(); p.position=pos; p.amount=count; p.lifetime=4.2; p.preprocess=4.2
	var pm=ParticleProcessMaterial.new()
	pm.direction=Vector3(0.25,-1,0); pm.spread=26.0; pm.initial_velocity_min=0.22; pm.initial_velocity_max=0.5
	pm.gravity=Vector3(0.14,-0.24,0); pm.scale_min=0.6; pm.scale_max=1.35
	pm.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents=Vector3(spread,0.3,spread*0.72)
	pm.angular_velocity_min=-120.0; pm.angular_velocity_max=120.0
	p.process_material=pm
	var q=QuadMesh.new(); q.size=Vector2(size,size*0.72)
	var m=StandardMaterial3D.new(); m.albedo_color=color; m.emission_enabled=true; m.emission=color; m.emission_energy_multiplier=0.85
	m.billboard_mode=BaseMaterial3D.BILLBOARD_PARTICLES; m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	q.material=m; p.draw_pass_1=q; parent.add_child(p); return p

func burst(parent,pos,color,count=30):
	var p=particles(parent,pos,color,count,0.55,1.35,0.075)
	p.one_shot=true; p.explosiveness=0.92; p.lifetime=1.15; p.preprocess=0.0; p.restart()
	return p

func water_mat():
	var sh=Shader.new()
	sh.code="shader_type spatial; render_mode blend_mix, depth_prepass_alpha, cull_disabled; uniform vec4 deep: source_color = vec4(0.05,0.32,0.55,0.86); uniform vec4 shallow: source_color = vec4(0.35,0.78,0.92,0.72); void vertex(){ VERTEX.y += sin(VERTEX.x*2.1+TIME*1.7)*0.025 + cos(VERTEX.z*3.0+TIME*1.3)*0.02; } void fragment(){ float w = sin(UV.x*90.0+TIME*2.2)*sin(UV.y*70.0-TIME*1.6); ALBEDO = mix(deep.rgb, shallow.rgb, 0.5+0.5*w); float foam = smoothstep(0.86,0.99,sin(UV.x*160.0+TIME*2.6)*sin(UV.y*130.0-TIME*2.0)); ALBEDO = mix(ALBEDO, vec3(1.0), foam*0.55); ALPHA = mix(deep.a, shallow.a, 0.5+0.5*w); ROUGHNESS = 0.08; METALLIC = 0.25; SPECULAR = 0.9; NORMAL_MAP = vec3(0.5+0.18*sin(UV.x*120.0+TIME*2.0), 0.5+0.18*cos(UV.y*110.0-TIME*1.7), 1.0); }"
	var m=ShaderMaterial.new(); m.shader=sh; return m

func add_mesh(parent,mesh,pos,c,rot=Vector3.ZERO,scale_v=Vector3.ONE,material=null):
	var n=MeshInstance3D.new(); n.mesh=mesh; n.position=pos; n.rotation=rot; n.scale=scale_v
	n.material_override=material if material else mat(c); n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(n); return n

func box(parent,pos,size,c,rot=Vector3.ZERO):
	var mesh=BoxMesh.new(); mesh.size=size
	mesh.subdivide_width=2; mesh.subdivide_height=2; mesh.subdivide_depth=2
	return add_mesh(parent,mesh,pos,c,rot)

func rbox(parent,pos,size,c,rot=Vector3.ZERO):
	# bevel-like rounded box: core + edge cylinders + corner spheres (shared mats)
	var n=Node3D.new(); n.position=pos; n.rotation=rot; parent.add_child(n)
	var r=min(size.x,min(size.y,size.z))*0.32
	box(n,Vector3.ZERO,size-Vector3(r,r,r)*0.7,c)
	for sx in [-1,1]: for sy in [-1,1]: for sz in [-1,1]:
		sphere(n,Vector3(sx*(size.x/2-r),sy*(size.y/2-r),sz*(size.z/2-r)),r,c)
	return n

func sphere(parent,pos,r,c,scale_v=Vector3.ONE,material=null):
	var mesh=SphereMesh.new(); mesh.radius=r; mesh.height=r*2
	mesh.radial_segments=40; mesh.rings=24
	return add_mesh(parent,mesh,pos,c,Vector3.ZERO,scale_v,material)

func cyl(parent,pos,r,h,c,rot=Vector3.ZERO,r_top=-1.0):
	var mesh=CylinderMesh.new(); mesh.top_radius=r if r_top<0 else r_top; mesh.bottom_radius=r; mesh.height=h
	mesh.radial_segments=40; mesh.rings=4
	return add_mesh(parent,mesh,pos,c,rot)

func cone(parent,pos,r,h,c,rot=Vector3.ZERO):
	return cyl(parent,pos,r,h,c,rot,0.015)

func capsule(parent,pos,r,h,c,rot=Vector3.ZERO):
	var mesh=CapsuleMesh.new(); mesh.radius=r; mesh.height=h; mesh.radial_segments=32; mesh.rings=12
	return add_mesh(parent,mesh,pos,c,rot)

func torus(parent,pos,inner,outer,c,rot=Vector3.ZERO):
	var mesh=TorusMesh.new(); mesh.inner_radius=inner; mesh.outer_radius=outer
	mesh.rings=40; mesh.ring_segments=18
	return add_mesh(parent,mesh,pos,c,rot)

func disc(parent,pos,r,h,c):
	return cyl(parent,pos,r,h,c)

func beam(parent,a,b,r,c):
	var mid=(a+b)/2; var d=b-a; var n=cyl(parent,mid,r,d.length(),c)
	n.quaternion=Quaternion(Vector3.UP,d.normalized())
	return n

func leaf(parent,pos,size,c,rot=Vector3.ZERO):
	return sphere(parent,pos,size,c,Vector3(1.7,0.28,0.75),null).rotated(Vector3.UP,rot.y) if false else _leaf(parent,pos,size,c,rot)

func _leaf(parent,pos,size,c,rot):
	var n=sphere(parent,pos,size,c,Vector3(1.7,0.28,0.75)); n.rotation=rot; return n

func rock(parent,pos,r,c=Color(0.52,0.5,0.47)):
	var n=model(parent,"rock_largeA.glb",pos-Vector3(0,r*0.35,0),r*2.4,rng.randf()*3.0)
	return n

func tree(parent,pos,s=1.0,leaf_c=Color(0.24,0.55,0.28)):
	var files=["tree_oak.glb","tree_detailed.glb","tree_pineDefaultA.glb"]
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	model(n,files[rng.randi()%3],Vector3.ZERO,s*1.45,rng.randf()*6.28)
	model(n,"plant_bushDetailed.glb",Vector3(0.55*s,0,0.35*s),s*1.35,rng.randf()*6.28)
	animated.append({"node":n,"base":pos,"speed":1.05,"phase":rng.randf()*6,"sway":0.03})
	return n

func flower(parent,pos,c):
	var files=["flower_redA.glb","flower_yellowA.glb","flower_purpleA.glb"]
	var n=model(parent,files[rng.randi()%3],pos,1.15,rng.randf()*6.28)
	return n

func grass_patch(parent,center,spread,count,tall=0.42):
	for i in count:
		var p=center+Vector3(rng.randf_range(-spread.x,spread.x),0,rng.randf_range(-spread.z,spread.z))
		var h=tall*rng.randf_range(0.7,1.35)
		var blade=cone(parent,p+Vector3(0,h/2,0),0.065,h,Color.WHITE,Vector3(rng.randf_range(-.22,.22),0,rng.randf_range(-.22,.22)))
		blade.material_override=grass_mat(Color(0.14,0.52,0.2).lightened(rng.randf_range(0,0.14)))
		if i%4==0: animated.append({"node":blade,"base":blade.position,"speed":1.9,"phase":rng.randf()*6,"sway":0.03})

func cloud(parent,pos,s=1.0):
	var n=Node3D.new(); n.position=pos; n.scale=Vector3.ONE*s; parent.add_child(n)
	var cm=mat(Color(1,0.99,0.97),1.0)
	sphere(n,Vector3.ZERO,0.62,Color.WHITE,Vector3(1.55,0.58,0.9),cm)
	sphere(n,Vector3(0.62,0.14,0.05),0.46,Color.WHITE,Vector3(1.25,0.62,0.85),cm)
	sphere(n,Vector3(-0.62,0.08,-0.05),0.44,Color.WHITE,Vector3(1.2,0.55,0.8),cm)
	sphere(n,Vector3(0.12,0.34,-0.12),0.42,Color.WHITE,Vector3(1.1,0.66,0.85),cm)
	animated.append({"node":n,"base":pos,"speed":0.28,"phase":rng.randf()*6,"sway":0.55})
	return n

func butterfly(parent,pos,c):
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	capsule(n,Vector3.ZERO,0.035,0.22,Color(0.2,0.16,0.14),Vector3(PI/2,0,0))
	_leaf(n,Vector3(0.14,0.05,0),0.13,c,Vector3(0,0,0.55))
	_leaf(n,Vector3(-0.14,0.05,0),0.13,c,Vector3(0,0,-0.55))
	animated.append({"node":n,"base":pos,"speed":1.5,"phase":rng.randf()*6,"sway":0.35})
	return n

func gear(parent,pos,r,c=Color(0.72,0.58,0.3)):
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	torus(n,Vector3.ZERO,r*0.62,r,c)
	for i in 8:
		var a=i*PI/4
		var tooth=rbox(n,Vector3(cos(a)*r*1.02,sin(a)*r*1.02,0),Vector3(r*.42,r*.34,r*.3),c)
		tooth.rotation.z=a
	cyl(n,Vector3.ZERO,r*0.28,r*0.34,Color(0.4,0.38,0.36),Vector3(PI/2,0,0))
	animated.append({"node":n,"base":pos,"speed":0.0,"phase":0,"sway":0.0,"spin":0.9})
	return n

func smoke(parent,pos):
	for i in 5:
		var p=pos+Vector3(i*0.13,i*0.34,0)
		var sm=StandardMaterial3D.new(); sm.albedo_color=Color(0.96,0.96,0.98,0.2); sm.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; sm.roughness=1.0; sm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		var s=sphere(parent,p,0.17+i*0.055,Color(0.94,0.94,0.96),Vector3(1.15,0.78,1),sm)
		animated.append({"node":s,"base":p,"speed":0.75+i*0.12,"phase":i*1.2,"sway":0.16})

func window_glow(parent,pos,size=Vector2(0.3,0.42),rot_y=0.0):
	var n=box(parent,pos,Vector3(size.x,size.y,0.06),Color(1,0.82,0.42))
	n.material_override=glow_mat(Color(1,0.8,0.4),1.25); n.rotation.y=rot_y
	box(parent,pos+Vector3(0,0,0.045),Vector3(size.x,0.045,0.03),Color(0.42,0.3,0.2)).rotation.y=rot_y
	box(parent,pos+Vector3(0,0,0.045),Vector3(0.045,size.y,0.03),Color(0.42,0.3,0.2)).rotation.y=rot_y
	return n

func pitched_roof(parent,pos,w,d,h,c):
	var n=Node3D.new(); n.position=pos; parent.add_child(n)
	var left=rbox(n,Vector3(-w*0.26,h*0.42,0),Vector3(w*0.62,0.14,d),c); left.rotation.z=0.62
	var right=rbox(n,Vector3(w*0.26,h*0.42,0),Vector3(w*0.62,0.14,d),c.darkened(0.07)); right.rotation.z=-0.62
	cyl(n,Vector3(0,h*0.78,0),0.09,d,c.darkened(0.16),Vector3(PI/2,0,0))
	for i in 7:
		var z=-d/2+0.18+i*(d-0.36)/6
		var t1=box(n,Vector3(-w*0.27,h*0.47,z),Vector3(w*0.58,0.045,0.09),c.lightened(0.09)); t1.rotation.z=0.62
		var t2=box(n,Vector3(w*0.27,h*0.47,z),Vector3(w*0.58,0.045,0.09),c.lightened(0.04)); t2.rotation.z=-0.62
	return n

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

func lane_boundary(center):
	# Identical fairytale perimeter for every lane: low hedge balls, pale stepping
	# stones and corner shrubs, all strictly inside the 10.7 x 8.6 lane.
	for i in 15:
		var x=-5.05+i*0.72
		for z in [-4.08,4.08]:
			sphere(self,center+Vector3(x,0.28,z),0.34,Color(0.3,0.58,0.32),Vector3(1.15,0.72,0.9))
			if i%3==0: flower(self,center+Vector3(x,0.58,z),[Color(1,0.62,0.72),Color(1,0.88,0.4),Color(0.96,0.96,1)][(i/3)%3])
	for i in 11:
		var z=-3.6+i*0.72
		for x in [-5.12,5.12]:
			sphere(self,center+Vector3(x,0.28,z),0.34,Color(0.32,0.6,0.34),Vector3(0.9,0.72,1.15))
			if i%3==1: disc(self,center+Vector3(x*0.94,0.2,z),0.2,0.07,Color(0.86,0.8,0.66))
	for sx in [-1,1]:
		for sz in [-1,1]:
			sphere(self,center+Vector3(sx*5.05,0.42,sz*4.02),0.46,Color(0.26,0.52,0.3),Vector3(1.1,0.85,1.0))
			flower(self,center+Vector3(sx*5.05,0.82,sz*4.02),Color(1,0.72,0.8))

func build_world():
	var sun=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-52,-32,0)
	sun.light_color=Color(1,0.9,0.76); sun.light_energy=0.9; sun.shadow_enabled=true
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance=60; add_child(sun)
	var fill=DirectionalLight3D.new(); fill.rotation_degrees=Vector3(-35,55,0)
	fill.light_color=Color(0.72,0.84,1); fill.light_energy=0.14; add_child(fill)
	var env=WorldEnvironment.new(); var e=Environment.new()
	var sky=Sky.new(); var sky_sh=Shader.new()
	sky_sh.code="shader_type sky; void sky(){ float h = clamp(EYEDIR.y, -0.12, 1.0); vec3 col = mix(vec3(0.78,0.88,1.0), vec3(0.32,0.66,0.98), smoothstep(-0.04,0.3,h)); col = mix(col, vec3(0.16,0.42,0.9), smoothstep(0.45,1.0,h)); float sun_d = max(dot(normalize(EYEDIR), normalize(vec3(-0.45,0.62,-0.64))),0.0); col += vec3(1.0,0.82,0.5)*pow(sun_d,180.0)*1.6 + vec3(1.0,0.78,0.52)*pow(sun_d,7.0)*0.34; vec2 cuv = EYEDIR.xz/(abs(EYEDIR.y)+0.28); float cl = sin(cuv.x*1.35+TIME*0.035)*sin(cuv.y*1.7-TIME*0.022)+sin((cuv.x+cuv.y)*2.6+TIME*0.05)*0.55; float cloud = smoothstep(0.82,1.38,cl)*smoothstep(0.03,0.3,h); col = mix(col, vec3(1.0,0.99,0.97), cloud*0.72); COLOR = col; }"
	var sm=ShaderMaterial.new(); sm.shader=sky_sh; sky.sky_material=sm
	e.background_mode=Environment.BG_SKY; e.sky=sky; e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color=Color(0.72,0.82,0.95); e.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	e.ambient_light_energy=0.24; e.tonemap_mode=Environment.TONE_MAPPER_ACES; e.tonemap_exposure=0.92; e.tonemap_white=1.05
	e.adjustment_enabled=true; e.adjustment_saturation=1.38; e.adjustment_contrast=1.05; e.adjustment_brightness=1.03
	e.fog_enabled=true; e.fog_light_color=Color(0.98,0.84,0.78); e.fog_density=0.0009; e.fog_sky_affect=0.0; e.fog_light_energy=0.4
	e.glow_enabled=false; e.glow_intensity=0.28; e.glow_strength=0.72; e.glow_bloom=0.08
	env.environment=e; add_child(env)
	cam=Camera3D.new(); cam.position=Vector3(0,19.5,23.5); cam.fov=50; add_child(cam); cam.look_at(Vector3(0,0,-0.7))
	# broad sculpted ground with rounded rim
	var ground=rbox(self,Vector3(0,-0.42,0),Vector3(43,0.65,24.5),Color.WHITE)
	for ch in ground.get_children(): ch.material_override=pbr_mat("grass001",Color(0.55,0.72,0.5),16.0)
	particles(self,Vector3(0,0.8,0),Color(1,0.92,0.62,0.8),170,19.0,0.8,0.05)
	falling_particles(self,Vector3(0,4.6,0),Color(1,0.78,0.88,0.85),80,18.0,0.075)
	particles(self,Vector3(0,0.35,0),Color(0.65,0.9,1,0.8),70,17.0,1.15,0.045)
	for i in 60:
		var x=-22.5+i*0.76
		sphere(self,Vector3(x,-0.18,12.7),0.42,Color(0.38,0.62,0.34),Vector3(1.25,0.55,0.8))
		sphere(self,Vector3(x,-0.18,-12.7),0.42,Color(0.32,0.55,0.32),Vector3(1.25,0.55,0.8))
	# layered smooth hills, background trees, clouds
	for i in 13:
		var x=-23+i*3.9; var h=1.7+sin(i*1.7)*0.6
		sphere(self,Vector3(x,-0.55,-15.6),3.4,Color(0.24,0.52,0.32).lightened(0.04*(i%3)),Vector3(1.5,h/2.2,0.9))
		sphere(self,Vector3(x+1.2,-0.2,-14.3),1.9,Color(0.3,0.6,0.36),Vector3(1.35,0.75,0.85))
		if i%2==0: tree(self,Vector3(x+0.6,0.6,-13.9),1.1)
	for i in 7: cloud(self,Vector3(-19+i*6.4,8.8+(i%2)*1.3,-16),1.45)
	# winding river: overlapping smooth discs + banks + sparkles
	for i in 45:
		var x=-22+i; var z=sin(i*0.42)*0.42
		disc(self,Vector3(x,0.0,z),0.82,0.1,Color(0.3,0.62,0.86))
		disc(self,Vector3(x,0.06,z),0.66,0.08,Color(0.45,0.76,0.94))
		if i%3==0:
			var sp=sphere(self,Vector3(x,0.16,z+0.25),0.09,Color.WHITE,Vector3(1.8,0.25,0.6),glow_mat(Color(0.85,0.97,1),0.8))
			animated.append({"node":sp,"base":sp.position,"speed":2.4,"phase":i,"sway":0.18})
		rock(self,Vector3(x,0.08,z+0.86),0.17,Color(0.62,0.6,0.55))
		rock(self,Vector3(x+0.4,0.08,z-0.86),0.15,Color(0.58,0.57,0.52))
	var river=MeshInstance3D.new(); var rpm=PlaneMesh.new(); rpm.size=Vector2(45,1.9); rpm.subdivide_width=96; rpm.subdivide_depth=8
	river.mesh=rpm; river.position=Vector3(0,0.14,0); river.material_override=water_mat(); add_child(river)
	for side in 2:
		for lane in 3:
			var z = 5.4 if side==0 else -5.4
			var center=Vector3(-11.4+lane*11.4,0,z)
			var lg=rbox(self,center+Vector3(0,-0.02,0),Vector3(10.7,0.34,8.6),Color.WHITE)
			for ch in lg.get_children(): ch.material_override=pbr_mat("grass001",Color(0.78,0.95,0.62),5.0)
			lane_boundary(center)
			grass_patch(self,center+Vector3(0,0.16,0),Vector3(4.4,0,3.3),30,0.4)
			for i in 7:
				flower(self,center+Vector3(rng.randf_range(-4.2,4.2),0.16,rng.randf_range(-3.2,3.2)),[Color(1,0.55,0.65),Color(1,0.86,0.35),Color(0.95,0.95,1)][i%3])
			butterfly(self,center+Vector3(rng.randf_range(-2.5,2.5),1.25,rng.randf_range(-2,2)),Color(0.95,0.62,0.85))
			tree(self,center+Vector3(-4.15,0.15,-3.05),0.8)
			tree(self,center+Vector3(4.2,0.15,3.05),0.68)
			rock(self,center+Vector3(4.15,0.2,-3.0),0.36)
			model(self,"plant_bushDetailed.glb",center+Vector3(-4.15,0.15,3.05),1.35,rng.randf()*6.28)
			falling_particles(self,center+Vector3(0,3.4,0),Color(1,0.82,0.9,0.75),16,4.6,0.065)

func build_deck():
	deck_node=Node3D.new(); deck_node.position=Vector3(17.4,0.12,7.9); deck_node.scale=Vector3.ONE*1.35; deck_node.rotation.y=0.38; add_child(deck_node)
	rbox(deck_node,Vector3(0,0.05,0),Vector3(1.75,0.12,2.45),Color(0.36,0.24,0.16))
	for i in 18:
		var c=rbox(deck_node,Vector3(sin(i*1.7)*0.018,0.14+i*0.052,cos(i*1.3)*0.018),Vector3(1.55,0.045,2.2),Color(0.94,0.9,0.82))
		c.rotation.y=sin(i)*0.018
	var top=MeshInstance3D.new(); var pm=PlaneMesh.new(); pm.size=Vector2(1.55,2.2); pm.subdivide_width=8; pm.subdivide_depth=8; top.mesh=pm
	top.position=Vector3(0,1.1,0)
	var tm=StandardMaterial3D.new(); tm.albedo_texture=load("res://assets/retro.jpg"); tm.roughness=0.55; top.material_override=tm
	deck_node.add_child(top)
	# loose cards fanned beside deck
	for i in 3:
		var loose=rbox(deck_node,Vector3(-1.15+i*0.18,0.08+i*0.035,0.65-i*0.2),Vector3(1.35,0.04,1.95),Color(0.95,0.91,0.83))
		loose.rotation.y=-0.35+i*0.22
	label3d(deck_node,Vector3(0,1.72,0),"MAZZO",44)
	animated.append({"node":deck_node,"base":deck_node.position,"speed":1.05,"phase":0,"sway":0.045})

func lane_pos(side,lane): return Vector3(-11.4+lane*11.4, 0.15, 5.4 if side==0 else -5.4)

func decorate_terrain(node, card):
	var name=card.name
	var ground_c=Color(0.44,0.72,0.36)
	if name.contains("Caverna") or name.contains("Purghe"): ground_c=Color(0.5,0.47,0.43)
	elif name.contains("Luria") or name.contains("Rovine") or name.contains("Monti"): ground_c=Color(0.82,0.76,0.55)
	elif name.contains("Yorkweather") or name.contains("Centrale") or name.contains("Big EB"): ground_c=Color(0.58,0.6,0.63)
	elif name.contains("Campo") or name.contains("Campi"): ground_c=Color(0.68,0.58,0.32)
	elif name.contains("Mercato"): ground_c=Color(0.8,0.68,0.46)
	elif name.contains("Serra") or name.contains("Giardini"): ground_c=Color(0.4,0.74,0.42)
	var tg=rbox(node,Vector3(0,0.03,0),Vector3(10.7,0.36,8.6),Color.WHITE)
	var tex="grass001"
	if name.contains("Caverna") or name.contains("Purghe") or name.contains("Rovine"): tex="rock023"
	elif name.contains("Campo") or name.contains("Campi") or name.contains("Mercato"): tex="ground037"
	elif name.contains("Yorkweather") or name.contains("Centrale") or name.contains("Big EB"): tex="metal032"
	for ch in tg.get_children(): ch.material_override=pbr_mat(tex,ground_c.lightened(0.55),5.0)
	var el0=identity(card)[0]
	particles(node,Vector3(0,0.8,0),Color(EL_COLORS[el0].r,EL_COLORS[el0].g,EL_COLORS[el0].b,0.85),52,4.6,1.0,0.055)
	falling_particles(node,Vector3(0,3.8,0),Color(1,0.8,0.9,0.8) if el0 in ["Botanico","Luce"] else Color(0.75,0.85,1,0.75),30,4.4,0.07)
	unique_landmark(node,card)
	# stepping-stone path + wooden fences with rails
	for i in 9:
		var z=-2.75+i*0.68
		disc(node,Vector3(sin(i*1.4)*0.16,0.24,z),0.34,0.09,Color(0.78,0.72,0.6))
		disc(node,Vector3(sin(i*1.4)*0.16,0.3,z),0.27,0.05,Color(0.86,0.8,0.68))
	for edge in [-3.05,3.05]:
		for i in 9:
			var x=-3.7+i*0.92
			cyl(node,Vector3(x,0.52,edge),0.065,0.72,Color(0.48,0.34,0.2),Vector3(0,0,sin(i)*0.05),0.05)
			sphere(node,Vector3(x,0.9,edge),0.085,Color(0.56,0.4,0.24))
		beam(node,Vector3(-3.75,0.68,edge),Vector3(3.75,0.68,edge),0.04,Color(0.55,0.4,0.25))
		beam(node,Vector3(-3.75,0.42,edge),Vector3(3.75,0.42,edge),0.035,Color(0.5,0.36,0.22))
	if name.contains("Praterie") or name.contains("Promontorio") or name.contains("Foresta") or name.contains("Giardini") or name.contains("Serra"):
		for i in 6:
			tree(node,Vector3(-3.0+i*1.18,0.18,-2.15+(i%2)*0.42),0.92+(i%3)*0.13,Color(0.23,0.54,0.29).lightened(0.04*(i%3)))
		tree(node,Vector3(3.15,0.18,2.25),0.78,Color(0.3,0.62,0.32))
		grass_patch(node,Vector3(0,0.2,0.7),Vector3(4.3,0,2.9),58,0.56)
		for i in 20:
			flower(node,Vector3(rng.randf_range(-4.3,4.3),0.2,rng.randf_range(-3.2,3.2)),[Color(1,0.52,0.64),Color(1,0.86,0.32),Color(0.96,0.96,1),Color(0.72,0.58,0.98)][i%4])
		for i in 3: cloud(node,Vector3(-2.4+i*2.4,4.7,-1.7),0.66)
		for i in 3: butterfly(node,Vector3(-2.2+i*2.1,1.35,0.9-i*0.5),[Color(0.96,0.62,0.85),Color(0.55,0.78,1),Color(1,0.82,0.35)][i])
		# little pond with reeds
		disc(node,Vector3(-2.85,0.24,2.15),0.72,0.08,Color(0.42,0.74,0.9))
		for i in 9:
			var a=i*0.7
			cone(node,Vector3(-2.85+cos(a)*0.72,0.55,2.15+sin(a)*0.72),0.035,0.7,Color(0.35,0.62,0.34),Vector3(sin(a)*0.18,0,cos(a)*0.18))
	elif name.contains("Campo") or name.contains("Campi"):
		for i in 8:
			var x=-3.15+i*0.9
			rbox(node,Vector3(x,0.26,0),Vector3(0.58,0.22,5.1),Color(0.52,0.39,0.24) if i%2==0 else Color(0.76,0.64,0.34))
			for j in 7:
				var z=-2.2+j*0.72
				var stalk=cyl(node,Vector3(x,0.72,z),0.025,0.85,Color(0.82,0.68,0.3),Vector3(sin(j+i)*0.12,0,cos(j)*0.12))
				sphere(node,Vector3(x,1.22,z),0.13,Color(0.96,0.8,0.34),Vector3(0.75,1.55,0.75))
				if j%3==0: animated.append({"node":stalk,"base":stalk.position,"speed":1.7,"phase":i+j,"sway":0.04})
		# scarecrow
		var sc=Node3D.new(); sc.position=Vector3(2.85,0.2,-2.0); node.add_child(sc)
		cyl(sc,Vector3(0,0.85,0),0.06,1.7,Color(0.48,0.34,0.2))
		beam(sc,Vector3(-0.62,1.28,0),Vector3(0.62,1.42,0),0.045,Color(0.48,0.34,0.2))
		rbox(sc,Vector3(0,1.05,0),Vector3(0.58,0.78,0.34),Color(0.72,0.42,0.3))
		sphere(sc,Vector3(0,1.78,0),0.3,Color(0.92,0.76,0.5))
		disc(sc,Vector3(0,2.02,0),0.48,0.07,Color(0.9,0.74,0.34)); cone(sc,Vector3(0,2.24,0),0.34,0.38,Color(0.9,0.74,0.34))
	elif name.contains("Caverna") or name.contains("Purghe") or name.contains("Rovine"):
		for i in 9:
			rock(node,Vector3(-3.3+i*0.82,0.62,-2.25),0.78,Color(0.52,0.5,0.47).lightened(0.03*(i%3)))
			rock(node,Vector3(-3.0+i*0.78,1.28,-2.45),0.58,Color(0.46,0.44,0.42))
		sphere(node,Vector3(0,0.92,-2.05),0.95,Color(0.1,0.09,0.1),Vector3(1.18,1.05,0.42))
		torus(node,Vector3(0,0.95,-1.72),0.72,0.92,Color(0.6,0.57,0.52))
		for i in 12:
			var cr=cone(node,Vector3(rng.randf_range(-3.4,3.4),0.48,rng.randf_range(-1.2,2.4)),0.14,rng.randf_range(0.55,1.05),Color(0.62,0.82,0.98))
			cr.material_override=glow_mat(Color(0.55,0.82,1),0.75); cr.rotation.z=rng.randf_range(-0.28,0.28)
		grass_patch(node,Vector3(0,0.2,1.8),Vector3(3.6,0,0.9),36,0.34)
	elif name.contains("Yorkweather") or name.contains("Centrale") or name.contains("Big EB") or name.contains("Luria") or name.contains("Monti"):
		var luce=name.contains("Luria") or name.contains("Monti")
		for i in 5:
			var x=-3.0+i*1.5; var h=1.25+(i%3)*0.62
			var b=Node3D.new(); b.position=Vector3(x,0.18,-2.15); node.add_child(b)
			rbox(b,Vector3(0,h/2,0),Vector3(1.08,h,1.0),Color(0.88,0.82,0.7) if luce else Color(0.62,0.65,0.7))
			if luce:
				sphere(b,Vector3(0,h+0.22,0),0.62,Color(0.92,0.68,0.34),Vector3(1,0.72,1))
				cyl(b,Vector3(0,h+0.72,0),0.05,0.5,Color(0.75,0.55,0.25)); sphere(b,Vector3(0,h+1.02,0),0.11,Color(1,0.86,0.4),Vector3.ONE,glow_mat(Color(1,0.84,0.38),1.5))
			else:
				pitched_roof(b,Vector3(0,h,0),1.28,1.18,0.62,Color(0.38,0.4,0.46))
				cyl(b,Vector3(0.34,h+0.72,-0.2),0.16,0.85,Color(0.48,0.48,0.52))
				smoke(b,Vector3(0.34,h+1.25,-0.2))
			for wy in [0.45,0.95]:
				if wy<h: window_glow(b,Vector3(-0.26,wy,0.53),Vector2(0.24,0.34)); window_glow(b,Vector3(0.26,wy,0.53),Vector2(0.24,0.34))
			rbox(b,Vector3(0,0.36,0.53),Vector3(0.36,0.72,0.07),Color(0.42,0.3,0.2))
		# street lamps / pipes / gears
		for i in 3:
			var x=-2.7+i*2.7
			cyl(node,Vector3(x,0.85,2.45),0.055,1.45,Color(0.35,0.36,0.4))
			sphere(node,Vector3(x,1.72,2.45),0.2,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.7))
			cone(node,Vector3(x,1.98,2.45),0.3,0.3,Color(0.4,0.42,0.48))
		if not luce:
			gear(node,Vector3(3.25,0.85,1.55),0.52)
			gear(node,Vector3(2.45,0.62,1.72),0.36,Color(0.62,0.64,0.68))
			beam(node,Vector3(-3.5,0.42,1.9),Vector3(3.5,0.42,1.9),0.11,Color(0.5,0.54,0.6))
	else:
		grass_patch(node,Vector3(0,0.2,0),Vector3(3.7,0,2.8),70,0.44)
		for i in 10:
			var s=sphere(node,Vector3(rng.randf_range(-3.2,3.2),0.55,rng.randf_range(-2.4,2.4)),0.2,EL_COLORS[identity(card)[0]],Vector3.ONE,glow_mat(EL_COLORS[identity(card)[0]],0.65))
			animated.append({"node":s,"base":s.position,"speed":1.6,"phase":i,"sway":0.14})
		for i in 4: tree(node,Vector3(-2.7+i*1.8,0.18,-2.2),0.82)


func eyes(parent,y,z,spread=0.16,r=0.055):
	for sx in [-1,1]:
		sphere(parent,Vector3(sx*spread,y,z),r,Color(0.12,0.1,0.1))
		sphere(parent,Vector3(sx*spread+r*0.35,y+r*0.4,z+r*0.75),r*0.32,Color.WHITE)

func build_creature_node(card):
	var n=Node3D.new(); var ids=identity(card); var main_c=EL_COLORS[ids[0]]
	# soft contact shadow disc
	disc(n,Vector3(0,0.035,0),0.72,0.035,Color(0.18,0.3,0.18))
	if card.name.contains("Maiale"):
		model(n,"pig.glb",Vector3(0,0.02,0),0.82,PI/2)
		particles(n,Vector3(0,1.25,0),Color(1,0.72,0.82,0.8),16,0.7,0.7,0.04)
	elif card.name.contains("Vagabondo"):
		model(n,"robot.glb",Vector3(0,0.02,0),0.98,0.0)
		particles(n,Vector3(0,1.8,0),Color(1,0.85,0.45,0.85),22,0.85,0.85,0.045)
	elif card.name.contains("Imperfect"):
		# G.R. Imperfect Machine: piccolo robot procedurale unico, antenna rotta
		rbox(n,Vector3(0,0.78,0),Vector3(0.92,1.05,0.72),Color(0.72,0.74,0.78))
		rbox(n,Vector3(0,1.62,0),Vector3(0.78,0.62,0.66),Color(0.8,0.82,0.86))
		for dx in [-0.18,0.18]: sphere(n,Vector3(dx,1.7,0.36),0.09,Color(1,0.42,0.38),Vector3.ONE,glow_mat(Color(1,0.4,0.36),1.6))
		beam(n,Vector3(0,1.95,0),Vector3(0.34,2.42,0),0.035,Color(0.45,0.47,0.52))
		sphere(n,Vector3(0.38,2.48,0),0.1,Color(1,0.42,0.38),Vector3.ONE,glow_mat(Color(1,0.4,0.36),1.8))
		gear(n,Vector3(0,0.82,0.42),0.3)
		for sx in [-1,1]:
			capsule(n,Vector3(sx*0.62,0.82,0),0.13,0.72,Color(0.62,0.65,0.7),Vector3(0,0,sx*0.3))
			capsule(n,Vector3(sx*0.26,0.18,0),0.15,0.36,Color(0.55,0.58,0.64))
		particles(n,Vector3(0,1.6,0),Color(1,0.62,0.4,0.85),20,0.8,0.9,0.04)
	elif card.subtype.contains("Vegetale") or card.name.contains("verdura") or card.name.contains("Arbusto") or card.name.contains("Florucertola") or card.name.contains("Negania") or card.name.contains("Bombospino"):
		var green=Color(0.36,0.68,0.32); var green_d=Color(0.25,0.52,0.27)
		capsule(n,Vector3(0,0.72,0),0.2,1.25,green_d)
		sphere(n,Vector3(0,1.42,0),0.58,green,Vector3(1.05,0.95,1))
		for i in 11:
			var a=i*TAU/11
			_leaf(n,Vector3(cos(a)*0.58,1.72+sin(i*2.1)*0.14,sin(a)*0.58),0.24,green.lightened(0.06*(i%3)),Vector3(0.35,-a,0.5))
		for i in 8:
			var a=i*TAU/8
			_leaf(n,Vector3(cos(a)*0.34,2.02,sin(a)*0.34),0.19,Color(1,0.62,0.74),Vector3(0.2,-a,0.65))
		sphere(n,Vector3(0,2.08,0),0.17,Color(1,0.84,0.32))
		eyes(n,1.5,0.54,0.18,0.065)
		sphere(n,Vector3(0.34,1.32,0.48),0.1,Color(0.98,0.62,0.62),Vector3(0.8,0.55,0.35))
		sphere(n,Vector3(-0.34,1.32,0.48),0.1,Color(0.98,0.62,0.62),Vector3(0.8,0.55,0.35))
		for sx in [-1,1]:
			beam(n,Vector3(sx*0.18,0.95,0),Vector3(sx*0.72,1.22,0.12),0.07,green_d)
			for f in 3: _leaf(n,Vector3(sx*0.8,1.28,0.12+(f-1)*0.13),0.13,green,Vector3(0,sx*0.6,(f-1)*0.35))
			beam(n,Vector3(sx*0.12,0.28,0),Vector3(sx*0.34,0.04,0.16),0.075,green_d)
			_leaf(n,Vector3(sx*0.42,0.08,0.24),0.17,green,Vector3(0,sx*0.4,0))
		if card.name.contains("Bombospino"):
			for i in 16:
				var a=i*TAU/16
				cone(n,Vector3(cos(a)*0.62,1.35+sin(i*1.7)*0.35,sin(a)*0.62),0.07,0.42,Color(0.72,0.58,0.34),Vector3(sin(a)*1.1,0,-cos(a)*1.1))
		if card.name.contains("Florucertola") or card.name.contains("Negania"):
			beam(n,Vector3(-0.2,0.45,-0.2),Vector3(-1.0,0.22,-0.55),0.11,green_d)
			cone(n,Vector3(-1.18,0.2,-0.62),0.14,0.5,green,Vector3(1.2,0,1.1))
	elif card.subtype.contains("Spirito"):
		var ghost=glass_mat(Color(0.78,0.92,1))
		sphere(n,Vector3(0,1.25,0),0.55,Color.WHITE,Vector3(1,1.18,1),ghost)
		for i in 7:
			var a=i*TAU/7
			cone(n,Vector3(cos(a)*0.42,0.48,sin(a)*0.42),0.16,0.72,Color.WHITE,Vector3(PI+sin(a)*0.25,0,cos(a)*0.25)).material_override=ghost
		eyes(n,1.38,0.5,0.17,0.07)
		sphere(n,Vector3(0,1.12,0.52),0.07,Color(0.25,0.35,0.55),Vector3(0.8,1.25,0.4))
		for sx in [-1,1]: capsule(n,Vector3(sx*0.62,1.05,0.08),0.11,0.62,Color.WHITE,Vector3(0,0,sx*0.75)).material_override=ghost
	else:
		# detailed humanoid / beast
		var cloth=main_c.darkened(0.08) if ids[0]!="Generico" else Color(0.55,0.42,0.3)
		if card.name=="Ingegnere": cloth=Color(0.3,0.52,0.82)
		elif card.name=="Agricoltore solitario": cloth=Color(0.38,0.68,0.36)
		var skin=Color(0.96,0.8,0.65)
		capsule(n,Vector3(0,0.98,0),0.43,1.32,cloth)
		torus(n,Vector3(0,0.78,0),0.34,0.46,Color(0.48,0.34,0.2),Vector3(PI/2,0,0))
		sphere(n,Vector3(0,1.88,0),0.39,skin)
		sphere(n,Vector3(0,2.08,-0.08),0.4,Color(0.42,0.3,0.2),Vector3(1,0.72,1))
		eyes(n,1.94,0.36,0.14,0.055)
		sphere(n,Vector3(0,1.82,0.4),0.055,skin.darkened(0.12))
		sphere(n,Vector3(0.24,1.76,0.32),0.085,Color(0.97,0.66,0.6),Vector3(0.8,0.55,0.35))
		sphere(n,Vector3(-0.24,1.76,0.32),0.085,Color(0.97,0.66,0.6),Vector3(0.8,0.55,0.35))
		disc(n,Vector3(0,2.28,0),0.56,0.07,main_c)
		cone(n,Vector3(0,2.58,0),0.42,0.62,main_c)
		sphere(n,Vector3(0.34,2.42,0.18),0.09,Color(1,0.84,0.35))
		for sx in [-1,1]:
			capsule(n,Vector3(sx*0.56,1.02,0.05),0.14,0.78,cloth,Vector3(0.12,0,sx*0.28))
			sphere(n,Vector3(sx*0.72,0.62,0.12),0.15,skin)
			capsule(n,Vector3(sx*0.24,0.34,0),0.16,0.62,Color(0.42,0.36,0.3))
			rbox(n,Vector3(sx*0.26,0.09,0.14),Vector3(0.32,0.17,0.54),Color(0.36,0.25,0.18))
		# tool / staff with glowing orb
		beam(n,Vector3(0.78,0.35,0.18),Vector3(0.92,1.95,0.18),0.045,Color(0.48,0.34,0.2))
		sphere(n,Vector3(0.94,2.08,0.18),0.16,main_c,Vector3.ONE,glow_mat(main_c,1.4))
		# backpack / satchel
		rbox(n,Vector3(0,1.05,-0.48),Vector3(0.58,0.72,0.28),Color(0.58,0.42,0.28))
		_leaf(n,Vector3(0.12,1.52,-0.52),0.18,Color(0.4,0.72,0.36),Vector3(0,0,0.5))
	unique_creature_accessory(n,card)
	label3d(n,Vector3(0,3.05,0),card.name,42)
	var stat=label3d(n,Vector3(0,0.2,0.92),"%d / %d"%[card.atk,card.hp],64,Color(1,0.95,0.6))
	n.set_meta("stat_label",stat)
	animated.append({"node":n,"base":Vector3.ZERO,"speed":1.9,"phase":rng.randf()*6,"sway":0.065,"bob_only":true})
	return n

func build_structure_node(card):
	var n=Node3D.new()
	disc(n,Vector3(0,0.04,0),1.05,0.05,Color(0.2,0.32,0.2))
	if card.name.contains("Granaio") or card.name.contains("Casa"):
		var wall=Color(0.78,0.5,0.34) if card.name.contains("Granaio") else Color(0.88,0.78,0.62)
		rbox(n,Vector3(0,0.82,0),Vector3(1.78,1.58,1.48),wall)
		for i in 5:
			box(n,Vector3(-0.72+i*0.36,0.82,0.76),Vector3(0.07,1.5,0.05),wall.darkened(0.16))
		pitched_roof(n,Vector3(0,1.62,0),2.15,1.85,0.85,Color(0.62,0.3,0.2))
		rbox(n,Vector3(0,0.68,0.78),Vector3(0.74,1.22,0.09),Color(0.42,0.27,0.16))
		box(n,Vector3(0,0.68,0.84),Vector3(0.08,1.16,0.04),Color(0.3,0.19,0.11))
		beam(n,Vector3(-0.32,0.25,0.85),Vector3(0.32,1.12,0.85),0.035,Color(0.3,0.19,0.11))
		sphere(n,Vector3(0.24,0.68,0.88),0.055,Color(0.85,0.68,0.3))
		window_glow(n,Vector3(-0.58,1.18,0.78),Vector2(0.34,0.42)); window_glow(n,Vector3(0.58,1.18,0.78),Vector2(0.34,0.42))
		cyl(n,Vector3(0,2.55,0),0.035,0.72,Color(0.48,0.34,0.2))
		var flag=rbox(n,Vector3(0.42,2.72,0),Vector3(0.82,0.36,0.045),Color(0.94,0.76,0.28))
		animated.append({"node":flag,"base":flag.position,"speed":3.1,"phase":0,"sway":0.09})
		# hay bales + barrels + fence
		for i in 2:
			var bale=cyl(n,Vector3(-1.18,0.38,0.55-i*0.72),0.38,0.62,Color(0.92,0.76,0.36),Vector3(PI/2,0,0))
			torus(n,Vector3(-1.18,0.38,0.55-i*0.72),0.3,0.4,Color(0.78,0.62,0.28))
		for i in 2:
			cyl(n,Vector3(1.12,0.42,-0.35+i*0.72),0.3,0.78,Color(0.58,0.4,0.26),Vector3.ZERO,0.26)
			torus(n,Vector3(1.12,0.62,-0.35+i*0.72),0.27,0.33,Color(0.4,0.4,0.44),Vector3(PI/2,0,0))
		if card.name.contains("Casa"):
			sphere(n,Vector3(0,2.25,0),0.95,Color(0.82,0.38,0.34),Vector3(1.25,0.62,1.1))
			for i in 9: sphere(n,Vector3(rng.randf_range(-0.85,0.85),2.52,rng.randf_range(-0.7,0.7)),0.11,Color(0.98,0.9,0.78))
	elif card.name.contains("Serra") or card.name.contains("Sede"):
		rbox(n,Vector3(0,0.22,0),Vector3(1.95,0.42,1.65),Color(0.72,0.66,0.55))
		var glass=sphere(n,Vector3(0,0.95,0),0.98,Color.WHITE,Vector3(1.02,0.92,0.86),glass_mat(Color(0.72,0.96,0.88)))
		animated.append({"node":glass,"base":glass.position,"speed":1.35,"phase":0,"sway":0.025})
		for i in 6:
			var a=i*PI/3
			beam(n,Vector3(cos(a)*0.95,0.42,sin(a)*0.8),Vector3(cos(a)*0.22,1.82,sin(a)*0.18),0.035,Color(0.42,0.55,0.48))
		torus(n,Vector3(0,0.48,0),0.82,0.96,Color(0.42,0.55,0.48),Vector3(PI/2,0,0))
		torus(n,Vector3(0,1.18,0),0.66,0.76,Color(0.42,0.55,0.48),Vector3(PI/2,0,0))
		sphere(n,Vector3(0,1.92,0),0.14,Color(0.85,0.68,0.3),Vector3.ONE,glow_mat(Color(1,0.84,0.4),1.1))
		tree(n,Vector3(-0.38,0.35,0),0.62)
		for i in 8: flower(n,Vector3(rng.randf_range(-0.75,0.75),0.42,rng.randf_range(-0.6,0.6)),[Color(1,0.58,0.7),Color(1,0.86,0.35),Color(0.75,0.62,1)][i%3])
		rbox(n,Vector3(0,0.72,0.86),Vector3(0.52,0.95,0.07),Color(0.55,0.72,0.66))
	elif card.name.contains("Fonderia") or card.name.contains("Raffinamento") or card.name.contains("Falciatore"):
		var metal=Color(0.58,0.62,0.68); var dark=Color(0.38,0.4,0.46)
		rbox(n,Vector3(0,0.78,0),Vector3(1.9,1.5,1.5),metal)
		for i in 6: box(n,Vector3(-0.78+i*0.31,0.78,0.77),Vector3(0.06,1.42,0.05),dark)
		pitched_roof(n,Vector3(0,1.55,0),2.15,1.8,0.72,dark)
		cyl(n,Vector3(0.58,2.05,-0.32),0.3,1.25,dark,Vector3.ZERO,0.24)
		torus(n,Vector3(0.58,2.68,-0.32),0.22,0.32,Color(0.72,0.58,0.32),Vector3(PI/2,0,0))
		smoke(n,Vector3(0.58,2.85,-0.32))
		rbox(n,Vector3(-0.42,0.62,0.78),Vector3(0.66,1.05,0.08),Color(0.3,0.24,0.2))
		sphere(n,Vector3(-0.42,0.62,0.85),0.24,Color(1,0.55,0.22),Vector3(1,1.25,0.35),glow_mat(Color(1,0.5,0.18),2.0))
		window_glow(n,Vector3(0.52,1.12,0.78),Vector2(0.42,0.42))
		gear(n,Vector3(1.08,0.82,0.42),0.46)
		gear(n,Vector3(-1.08,0.58,0.35),0.34,Color(0.66,0.68,0.72))
		beam(n,Vector3(-1.0,1.45,-0.55),Vector3(1.0,1.45,-0.55),0.1,Color(0.5,0.54,0.6))
		for i in 7:
			var spark=sphere(n,Vector3(rng.randf_range(-0.7,0.7),rng.randf_range(1.5,2.3),0.65),0.045,Color(1,0.72,0.3),Vector3.ONE,glow_mat(Color(1,0.66,0.25),2.2))
			animated.append({"node":spark,"base":spark.position,"speed":3.6,"phase":i,"sway":0.16})
		if card.name.contains("Falciatore"):
			beam(n,Vector3(0.85,0.5,0.72),Vector3(1.45,1.85,0.72),0.05,Color(0.48,0.34,0.2))
			var blade=torus(n,Vector3(1.48,1.95,0.72),0.34,0.48,Color(0.82,0.86,0.9))
			animated.append({"node":blade,"base":blade.position,"speed":0,"phase":0,"sway":0,"spin":1.6})
	else:
		# detailed tower / castle / temple
		cyl(n,Vector3(0,1.05,0),0.82,2.1,Color(0.86,0.8,0.7),Vector3.ZERO,0.72)
		for i in 8:
			var a=i*TAU/8
			rbox(n,Vector3(cos(a)*0.78,2.22,sin(a)*0.78),Vector3(0.3,0.42,0.3),Color(0.8,0.74,0.64))
		cone(n,Vector3(0,2.85,0),1.02,1.05,Color(0.62,0.34,0.28))
		cyl(n,Vector3(0,3.55,0),0.035,0.62,Color(0.48,0.34,0.2))
		var flag=rbox(n,Vector3(0.36,3.68,0),Vector3(0.7,0.32,0.045),EL_COLORS[identity(card)[0]])
		animated.append({"node":flag,"base":flag.position,"speed":3.0,"phase":0,"sway":0.08})
		rbox(n,Vector3(0,0.68,0.78),Vector3(0.58,1.2,0.09),Color(0.4,0.27,0.17))
		sphere(n,Vector3(0.18,0.68,0.86),0.055,Color(0.85,0.68,0.3))
		window_glow(n,Vector3(0,1.72,0.76),Vector2(0.36,0.5))
		window_glow(n,Vector3(-0.62,1.25,0.52),Vector2(0.28,0.4))
		window_glow(n,Vector3(0.62,1.25,0.52),Vector2(0.28,0.4))
		for i in 5: rock(n,Vector3(-0.95+i*0.48,0.16,0.92),0.2,Color(0.62,0.6,0.55))
		grass_patch(n,Vector3(0,0.08,1.0),Vector3(1.0,0,0.28),24,0.34)
	unique_structure_accessory(n,card)
	label3d(n,Vector3(0,3.35,0),card.name,40)
	return n


# ---------- modelli unici per carta (nessuna coppia condivide modello) ----------
func unique_landmark(node,card):
	var n=Node3D.new(); n.position=Vector3(3.65,0.18,-2.75); n.scale=Vector3.ONE*0.85; node.add_child(n)
	match card.name:
		"Praterie":
			disc(n,Vector3(0,0.1,0),0.85,0.12,Color(0.5,0.8,0.95))
			for i in 6: flower(n,Vector3(cos(i*1.05)*0.95,0.24,sin(i*1.05)*0.95),[Color(1,0.6,0.75),Color(1,0.88,0.4)][i%2])
		"Campo agricolo":
			cyl(n,Vector3(0,0.55,0),0.09,1.1,Color(0.5,0.36,0.22))
			sphere(n,Vector3(0,1.35,0),0.42,Color(0.95,0.78,0.42))
			disc(n,Vector3(0,1.68,0),0.62,0.08,Color(0.92,0.74,0.36))
		"Campi giurati":
			for i in 3:
				cyl(n,Vector3(-0.7+i*0.7,0.85,0),0.05,1.7,Color(0.5,0.36,0.22))
				var f=rbox(n,Vector3(-0.38+i*0.7,1.48,0),Vector3(0.62,0.36,0.04),[Color(0.35,0.75,0.42),Color(1,0.84,0.35),Color(0.96,0.55,0.65)][i])
				animated.append({"node":f,"base":f.position,"speed":3.2,"phase":i,"sway":0.07})
		"Serra di Yuva":
			sphere(n,Vector3(0,0.75,0),0.85,Color.WHITE,Vector3(1,0.9,1),glass_mat(Color(0.72,0.96,0.88)))
			tree(n,Vector3(0,0.1,0),0.55)
		"Mercato":
			rbox(n,Vector3(0,0.45,0),Vector3(1.7,0.9,1.1),Color(0.94,0.86,0.72))
			for i in 5: cone(n,Vector3(-0.72+i*0.36,1.18,0),0.24,0.55,Color(0.92,0.38,0.38) if i%2 else Color(1,0.97,0.9))
			for i in 5: sphere(n,Vector3(-0.6+i*0.3,0.98,0.42),0.14,[Color(0.94,0.38,0.38),Color(1,0.72,0.3),Color(0.5,0.82,0.45)][i%3])
		"Giardini superiori":
			for i in 3:
				disc(n,Vector3(0,0.18+i*0.34,0),1.05-i*0.26,0.3,Color(0.42,0.74,0.42).lightened(i*0.06))
				for j in 6: flower(n,Vector3(cos(j*1.05)*(0.95-i*0.26),0.42+i*0.34,sin(j*1.05)*(0.95-i*0.26)),Color(1,0.68,0.82))
		"Promontorio Fatato":
			rock(n,Vector3(0,0.5,0),1.05)
			tree(n,Vector3(0,0.85,0),0.8)
			particles(n,Vector3(0,1.9,0),Color(0.72,0.95,1,0.95),30,0.9,0.8,0.05)
		"Purghe di Porcupine":
			for i in 11:
				var a=i*0.57
				cone(n,Vector3(cos(a)*0.62,0.55,sin(a)*0.62),0.07,1.15,Color(0.36,0.28,0.26),Vector3(sin(a)*0.5,0,-cos(a)*0.5))
			sphere(n,Vector3(0,0.42,0),0.55,Color(0.48,0.38,0.34),Vector3(1.15,0.75,1))
		"Luria (Citta)":
			sphere(n,Vector3(0,1.15,0),0.72,Color(0.95,0.72,0.36),Vector3(1,0.8,1))
			cyl(n,Vector3(0,0.45,0),0.62,0.9,Color(0.97,0.93,0.84),Vector3.ZERO,0.55)
			sphere(n,Vector3(0,1.95,0),0.16,Color(1,0.88,0.45),Vector3.ONE,glow_mat(Color(1,0.86,0.42),1.8))
		"Rovine proibite":
			for i in 3:
				var col=cyl(n,Vector3(-0.7+i*0.7,0.65,0),0.24,1.3-i*0.28,Color(0.86,0.83,0.76),Vector3(0,0,(i-1)*0.09))
				disc(n,Vector3(-0.7+i*0.7,1.36-i*0.28,0),0.32,0.14,Color(0.78,0.75,0.68))
			particles(n,Vector3(0,1.5,0),Color(1,0.84,0.45,0.9),24,1.0,0.7,0.05)
		"Foresta degli spiriti animali":
			pine_landmark(n)
			var ghost=sphere(n,Vector3(0.75,1.15,0.3),0.42,Color.WHITE,Vector3(1,1.2,1),glass_mat(Color(0.8,0.94,1)))
			animated.append({"node":ghost,"base":ghost.position,"speed":1.5,"phase":0,"sway":0.18})
		"Monti dei miracoli":
			cone(n,Vector3(0,1.05,0),1.05,2.1,Color(0.68,0.74,0.9))
			cone(n,Vector3(0,1.92,0),0.42,0.75,Color(1,1,1))
			particles(n,Vector3(0,2.35,0),Color(1,0.9,0.55,0.95),30,0.7,0.7,0.05)
		"Yorkweather City":
			rbox(n,Vector3(0,0.95,0),Vector3(0.85,1.9,0.85),Color(0.82,0.86,0.94))
			disc(n,Vector3(0,1.62,0.46),0.34,0.07,Color(1,0.94,0.78))
			beam(n,Vector3(0,1.62,0.52),Vector3(0.2,1.78,0.52),0.03,Color(0.3,0.3,0.36))
			beam(n,Vector3(0,1.62,0.52),Vector3(-0.14,1.44,0.52),0.03,Color(0.3,0.3,0.36))
			cone(n,Vector3(0,2.25,0),0.62,0.72,Color(0.42,0.48,0.62))
		"Centrale di produzione R-13":
			gear(n,Vector3(0,0.95,0),0.72)
			cyl(n,Vector3(0.85,0.85,-0.3),0.2,1.7,Color(0.58,0.62,0.7),Vector3.ZERO,0.16)
			smoke(n,Vector3(0.85,1.85,-0.3))
		"Big EB 7600":
			rbox(n,Vector3(0,0.72,0),Vector3(1.9,1.44,1.2),Color(0.66,0.7,0.78))
			for i in 3: gear(n,Vector3(-0.6+i*0.6,0.72,0.66),0.27)
			label3d(n,Vector3(0,1.72,0),"EB 7600",44,Color(1,0.92,0.66))
		_:
			flower(n,Vector3.ZERO,Color(1,0.7,0.85))
	return n

func pine_landmark(n):
	for i in 3:
		var x=-0.75+i*0.75
		cyl(n,Vector3(x,0.3,0),0.09,0.6,Color(0.45,0.32,0.2))
		cone(n,Vector3(x,1.15,0),0.58,1.7,Color(0.2,0.52,0.34))
		cone(n,Vector3(x,1.75,0),0.42,1.25,Color(0.24,0.58,0.38))

func unique_creature_accessory(n,card):
	match card.name:
		"Maiale":
			# fiocco rosa unico
			for sx in [-1,1]: sphere(n,Vector3(0.32+sx*0.16,1.62,0.28),0.14,Color(0.96,0.45,0.66),Vector3(1.25,0.7,0.7))
			sphere(n,Vector3(0.32,1.62,0.34),0.09,Color(0.9,0.3,0.52))
		"Agricoltore solitario":
			beam(n,Vector3(0.78,0.25,0.25),Vector3(1.12,1.15,0.25),0.04,Color(0.5,0.36,0.22))
			box(n,Vector3(1.18,1.22,0.25),Vector3(0.34,0.07,0.2),Color(0.72,0.76,0.82))
			sphere(n,Vector3(-0.72,0.32,0.42),0.3,Color(0.92,0.76,0.4),Vector3(1,0.72,1))
		"Botanico zombie":
			rbox(n,Vector3(-0.78,0.95,0.42),Vector3(0.5,0.68,0.14),Color(0.62,0.24,0.26))
			box(n,Vector3(-0.78,0.95,0.5),Vector3(0.06,0.62,0.03),Color(0.95,0.9,0.78))
			particles(n,Vector3(0,2.2,0),Color(0.65,1,0.6,0.85),18,0.7,0.7,0.045)
		"Piccolo uomo verdura":
			n.scale=Vector3.ONE*0.78
			flower(n,Vector3(0.62,0.55,0.5),Color(1,0.62,0.78))
		"Grande uomo verdura":
			n.scale=Vector3.ONE*1.22
			for i in 5: sphere(n,Vector3(-0.6+i*0.3,2.42,0.18),0.13,Color(1,0.84,0.35))
		"Cavalier Arbusto":
			var shield=rbox(n,Vector3(0.82,1.05,0.42),Vector3(0.14,1.05,0.78),Color(0.78,0.84,0.92))
			flower(n,Vector3(0.92,1.15,0.42),Color(0.4,0.78,0.45))
			beam(n,Vector3(-0.82,0.7,0.42),Vector3(-1.18,1.95,0.42),0.045,Color(0.86,0.9,0.96))
			cone(n,Vector3(0,2.62,0),0.16,0.62,Color(0.95,0.45,0.5))
		"Bombospino":
			for i in 5: sphere(n,Vector3(-0.55+i*0.28,2.28,0.1),0.14,Color(0.62,0.44,0.28))
		"Florucertola":
			for i in 5: cone(n,Vector3(-0.62+i*0.3,2.18,0),0.13,0.44,Color(0.96,0.62,0.78))
			beam(n,Vector3(-0.55,0.45,-0.3),Vector3(-1.35,0.22,-0.65),0.1,Color(0.42,0.72,0.42))
		"Negania dei Fiori":
			for i in 7:
				var a=i*0.9
				flower(n,Vector3(cos(a)*0.72,2.3+sin(a)*0.16,sin(a)*0.72),Color(0.96,0.6,0.82))
			beam(n,Vector3(0.3,0.5,-0.3),Vector3(1.15,0.85,-0.7),0.11,Color(0.4,0.72,0.48))
			sphere(n,Vector3(1.28,0.92,-0.75),0.3,Color(0.48,0.8,0.55),Vector3(1.25,0.85,1))
		"Draghetto del frutteto":
			for sx in [-1,1]:
				var wing=sphere(n,Vector3(sx*0.92,1.72,-0.28),0.62,Color(0.98,0.76,0.84),Vector3(1.25,0.72,0.16),glass_mat(Color(0.98,0.76,0.84)))
				wing.rotation.z=sx*0.5
				cone(n,Vector3(sx*0.3,2.62,0),0.11,0.48,Color(0.98,0.94,0.82),Vector3(0,0,-sx*0.25))
			for i in 4: sphere(n,Vector3(-0.72,0.42+i*0.3,0.48),0.13,Color(0.94,0.36,0.36))
		"V.C. 34 Il Vagabondo":
			rbox(n,Vector3(0,1.35,-0.62),Vector3(0.78,0.95,0.4),Color(0.78,0.42,0.34))
			disc(n,Vector3(0,2.62,0),0.62,0.08,Color(0.95,0.78,0.4))
			cone(n,Vector3(0,2.88,0),0.46,0.5,Color(0.95,0.78,0.4))
			beam(n,Vector3(0.88,0.25,0.3),Vector3(1.05,1.9,0.3),0.045,Color(0.5,0.36,0.22))
		"Ingegnere":
			# casco giallo + chiave inglese, umanoide unico (niente robot condiviso)
			sphere(n,Vector3(0,2.24,0),0.44,Color(0.98,0.8,0.28),Vector3(1,0.62,1))
			disc(n,Vector3(0,2.16,0),0.58,0.07,Color(0.95,0.74,0.24))
			beam(n,Vector3(-0.78,0.62,0.42),Vector3(-1.18,1.32,0.42),0.055,Color(0.72,0.76,0.82))
			torus(n,Vector3(-1.24,1.42,0.42),0.13,0.22,Color(0.72,0.76,0.82))
			gear(n,Vector3(0.86,0.55,0.45),0.3)
	return n

func unique_structure_accessory(n,card):
	match card.name:
		"Granaio":
			particles(n,Vector3(0,2.9,0),Color(1,0.88,0.5,0.85),18,1.0,0.7,0.045)
		"Casa fungo":
			for i in 6: flower(n,Vector3(-1.0+i*0.4,0.18,1.05),Color(1,0.66,0.78))
		"Caverna":
			# arco roccioso unico davanti alla torre generica: copre e distingue
			for i in 7:
				var a=PI*i/6
				rock(n,Vector3(cos(a)*1.05,0.35+sin(a)*1.55,0.95),0.52)
			sphere(n,Vector3(0,0.85,0.9),0.72,Color(0.08,0.08,0.12),Vector3(1,1.18,0.4))
			for i in 4:
				var cr=cone(n,Vector3(-0.95+i*0.62,0.42,1.15),0.13,0.62,Color(0.62,0.86,1))
				cr.material_override=glow_mat(Color(0.55,0.85,1),0.9)
		"Sede del seme":
			sphere(n,Vector3(0,1.0,0.55),0.46,Color(0.62,0.44,0.28),Vector3(0.85,1.2,0.85))
			beam(n,Vector3(0,1.42,0.55),Vector3(0,1.95,0.55),0.05,Color(0.42,0.74,0.42))
			flower(n,Vector3(0,2.08,0.55),Color(0.96,0.62,0.82))
		"Falciatore per disabilitazioni":
			particles(n,Vector3(1.2,2.1,0.7),Color(0.85,0.95,1,0.9),20,0.6,0.7,0.045)
		"Triste castello di Caroto":
			# castello-carota arancione: torri laterali a carota
			for sx in [-1,1]:
				cone(n,Vector3(sx*1.05,1.05,0.25),0.52,2.1,Color(0.95,0.55,0.28),Vector3(PI,0,0))
				for i in 5: _leaf(n,Vector3(sx*1.05+cos(i*1.26)*0.28,2.28,0.25+sin(i*1.26)*0.28),0.2,Color(0.4,0.76,0.4),Vector3(0.4,i*1.26,0.5))
			particles(n,Vector3(0,3.2,0),Color(0.72,0.82,1,0.8),16,0.9,0.5,0.045)
		"Fonderia BioTech":
			particles(n,Vector3(0,2.6,0.6),Color(1,0.66,0.34,0.95),30,0.9,1.1,0.05)
		"Raffinamento BioTech":
			for i in 3:
				var tube=cyl(n,Vector3(-0.72+i*0.72,2.15,0.35),0.24,0.95,Color.WHITE,Vector3.ZERO,0.2)
				tube.material_override=glass_mat(Color(0.72,0.92,1))
				sphere(n,Vector3(-0.72+i*0.72,1.95,0.35),0.18,Color(0.5,0.9,0.62),Vector3.ONE,glow_mat(Color(0.45,0.92,0.58),1.2))
	return n

func build_magic_node(card):
	var n=Node3D.new()
	disc(n,Vector3(0,0.04,0),0.62,0.04,Color(0.2,0.32,0.2))
	var el=EL_COLORS[identity(card)[0]]
	match card.name:
		"Semitrappola":
			sphere(n,Vector3(0,0.62,0),0.62,Color(0.52,0.8,0.42),Vector3(1.15,0.82,1))
			for i in 8: cone(n,Vector3(-0.52+i*0.15,1.08,0.34),0.07,0.4,Color(1,0.98,0.9))
			beam(n,Vector3(0,1.08,0),Vector3(0,1.62,0),0.045,Color(0.4,0.72,0.4))
			flower(n,Vector3(0,1.78,0),Color(1,0.88,0.42))
		"Confinamento":
			for i in 6:
				var a=i*TAU/6
				beam(n,Vector3(cos(a)*0.58,0.05,sin(a)*0.58),Vector3(cos(a)*0.58,1.65,sin(a)*0.58),0.04,Color(0.42,0.46,0.56))
			torus(n,Vector3(0,1.68,0),0.48,0.62,Color(0.42,0.46,0.56),Vector3(PI/2,0,0))
			sphere(n,Vector3(0,0.92,0.62),0.2,Color(0.95,0.8,0.36),Vector3.ONE,glow_mat(Color(1,0.84,0.4),1.2))
		"Rosario":
			for i in 18:
				var a=i*TAU/18
				sphere(n,Vector3(cos(a)*0.62,1.05+sin(a)*0.62,0),0.11,Color(0.92,0.44,0.34))
			beam(n,Vector3(0,0.42,0),Vector3(0,-0.05,0),0.04,Color(0.78,0.62,0.34))
			beam(n,Vector3(-0.22,0.22,0),Vector3(0.22,0.22,0),0.04,Color(0.78,0.62,0.34))
		"Olio per guarnizioni":
			rbox(n,Vector3(0,0.72,0),Vector3(0.78,1.25,0.62),Color(0.74,0.8,0.88))
			beam(n,Vector3(0.18,1.35,0),Vector3(0.78,1.82,0),0.07,Color(0.6,0.66,0.76))
			sphere(n,Vector3(0.84,1.9,0),0.13,Color(1,0.82,0.34),Vector3.ONE,glow_mat(Color(1,0.82,0.36),1.4))
			gear(n,Vector3(0,0.72,0.36),0.3)
		"Sacca di Poter":
			sphere(n,Vector3(0,0.72,0),0.68,Color(0.7,0.52,0.34),Vector3(1,1.08,1))
			torus(n,Vector3(0,1.42,0),0.24,0.36,Color(0.92,0.78,0.44),Vector3(PI/2,0,0))
			flower(n,Vector3(0,0.82,0.62),Color(0.66,0.96,0.74))
		"Florealizzazione":
			sphere(n,Vector3(0,0.95,0),0.55,Color(0.8,0.8,0.84),Vector3(1,1.08,1))
			for i in 8:
				var a=i*TAU/8
				flower(n,Vector3(cos(a)*0.66,0.95+sin(a)*0.6,0.32),Color(0.96,0.62,0.82))
		"Aggrovigliare":
			for i in 5:
				var t=torus(n,Vector3(0,0.35+i*0.3,0),0.42+i*0.07,0.56+i*0.07,Color(0.36,0.72,0.4),Vector3(PI/2+i*0.22,0,i*0.4))
				animated.append({"node":t,"base":t.position,"speed":1.8,"phase":i,"sway":0.05})
			flower(n,Vector3(0.62,1.72,0.3),Color(0.96,0.66,0.84))
		"Parassita del maiale":
			for i in 6:
				sphere(n,Vector3(-0.65+i*0.26,0.62+sin(i*1.2)*0.22,0),0.2,Color(0.58,0.84,0.46))
			sphere(n,Vector3(0.82,0.92,0),0.26,Color(0.66,0.9,0.52))
			for dx in [-0.09,0.09]: sphere(n,Vector3(0.98,1.02,dx),0.045,Color(0.2,0.3,0.2))
		"Ripristino del Paesaggio":
			for i in 3:
				var t=torus(n,Vector3(0,1.05,0),0.34+i*0.24,0.46+i*0.24,[Color(0.55,0.82,1),Color(0.58,0.88,0.58),Color(1,0.88,0.5)][i])
				animated.append({"node":t,"base":t.position,"speed":0,"phase":0,"sway":0,"spin":0.7+i*0.3})
			tree(n,Vector3(0,0.05,0),0.62)
		"Carnificazione":
			sphere(n,Vector3(0,0.78,0),0.72,Color(0.94,0.6,0.62),Vector3(1.18,0.86,1))
			for i in 7: sphere(n,Vector3(rng.randf_range(-0.55,0.55),rng.randf_range(0.5,1.15),0.55),0.18,Color(0.98,0.74,0.76))
			for dx in [-0.26,0.26]: sphere(n,Vector3(dx,0.95,0.66),0.07,Color(0.48,0.2,0.24))
		"Lilla oscuro":
			tree(n,Vector3(0,0.05,0),0.92,Color(0.66,0.52,0.9))
			particles(n,Vector3(0,2.0,0),Color(0.82,0.66,1,0.95),34,1.0,0.8,0.055)
		"Cubo convertitore verde":
			var cube=rbox(n,Vector3(0,0.92,0),Vector3(1.05,1.05,1.05),Color(0.42,0.86,0.54))
			cube.rotation=Vector3(0.5,0.7,0.2)
			gear(n,Vector3(0,0.92,0.62),0.34,Color(0.92,0.98,0.9))
			animated.append({"node":cube,"base":cube.position,"speed":1.4,"phase":0,"sway":0.1,"spin":0.55})
		_:
			sphere(n,Vector3(0,1.0,0),0.5,el,Vector3.ONE,glow_mat(el,1.3))
	particles(n,Vector3(0,1.25,0),Color(el.r,el.g,el.b,0.9),26,0.85,0.9,0.05)
	label3d(n,Vector3(0,2.45,0),card.name,38)
	animated.append({"node":n,"base":Vector3.ZERO,"speed":1.7,"phase":rng.randf()*6,"sway":0.06,"bob_only":true})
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
		if a.has("spin"): a.node.rotation.y += a.spin*0.016

# Mazzo sensato Botanico vegetali/agricoltori (40 carte, legale):
# Terreni/Strutture singleton, Creature/Magie max 4 copie, identita' Botanico
# (Purghe di Porcupine Sangue e' l'unico splash: punisce chi attacca quella lane).
const DECK_LIST = {
	"Campo agricolo":1,"Praterie":1,"Campi giurati":1,"Serra di Yuva":1,"Mercato":1,
	"Promontorio Fatato":1,"Foresta degli spiriti animali":1,"Purghe di Porcupine":1,
	"Sede del seme":1,"Falciatore per disabilitazioni":1,"Casa fungo":1,"Granaio":1,
	"Caverna":1,"Triste castello di Caroto":1,
	"Agricoltore solitario":4,"Piccolo uomo verdura":4,"Maiale":4,"Bombospino":2,
	"Cavalier Arbusto":2,"Negania dei Fiori":3,"Florucertola":2,"Grande uomo verdura":1,
	"Semitrappola":2,"Parassita del maiale":1,"Sacca di Poter":1}

func make_deck():
	var deck=[]
	for name in DECK_LIST.keys():
		if name=="Campo agricolo": continue # terreno iniziale scelto, gia' in campo
		for i in DECK_LIST[name]: deck.append(find_card(name))
	deck.shuffle(); return deck

func new_player():
	return {"life":25,"deck":make_deck(),"hand":[],"mana":{},"vegetali":0,"ingranaggi":0,"lanes":[null,null,null]}

func new_game():
	players=[new_player(),new_player()]
	for side in 2:
		# starting terrain chosen: player Praterie for demo/choice via log, AI Yorkweather
		var start_name = "Campo agricolo"
		for c in card_pool():
			if c.name==start_name: place_terrain(side,0,c,true)
		draw_cards(side,5)
		ensure_terrain_in_hand(side)
	log_msg("Terreno iniziale scelto: Campo agricolo. Clicca una carta in mano, poi una lane.")
	refresh_ui()

func find_card(n):
	for c in card_pool(): if c.name==n: return c.duplicate(true)
	return null

func draw_cards(side,n):
	if side==0 and n>0: play_sfx("draw")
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
	var tw=create_tween(); tw.tween_property(node,"scale",Vector3(1.34,1.12,1.36),0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	burst(self,node.position+Vector3(0,1.2,0),Color(1,0.88,0.6,0.95),44)
	play_sfx("terrain",-5.0)
	return st

func spawn_structure(side,lane,card,free=false):
	var st=players[side].lanes[lane]; if not st: return null
	if st.structures.size()>=st.card.slots: log_msg("Nessuno slot struttura libero"); return null
	var node=build_structure_node(card)
	node.position=lane_pos(side,lane)+Vector3(-3.6+st.structures.size()*3.3,0.15,-2.4 if side==0 else 2.4)
	add_child(node)
	var s={"card":card,"node":node,"hits":0,"max_hits":3 if card.defensive else 2,"covered":[]}
	play_sfx("structure",-6.0)
	st.structures.append(s); pickables.append({"node":node,"kind":"Struttura","side":side,"lane":lane,"ref":s})
	node.scale=Vector3(0.3,0.3,0.3); var tw=create_tween(); tw.tween_property(node,"scale",Vector3(1.55,1.55,1.55),0.45).set_trans(Tween.TRANS_BACK)
	return s

func spawn_creature(side,lane,card,free=false):
	var st=players[side].lanes[lane]; if not st: log_msg("Serve un terreno in quella lane"); return null
	var ids=identity(card); var ok=false
	for id in ids: if st.card.prod.has(id) or id=="Generico": ok=true
	if not ok: log_msg("Identita' di mana non compresa nel terreno"); return null
	var node=build_creature_node(card)
	var idx=st.creatures.size()
	node.position=lane_pos(side,lane)+Vector3(-2.7+idx*2.5,0.15,1.15 if side==0 else -1.15)
	add_child(node)
	var cr={"card":card,"node":node,"hp":card.hp,"atk":card.atk,"sick":not free,"covered_by":null,"attacked":false,"side":side,"lane":lane}
	play_sfx("creature",-6.0)
	st.creatures.append(cr); pickables.append({"node":node,"kind":"Creatura","side":side,"lane":lane,"ref":cr})
	var target_s=1.55
	if card.name=="Piccolo uomo verdura": target_s=1.18
	elif card.name=="Grande uomo verdura": target_s=1.9
	node.scale=Vector3(0.3,0.3,0.3); var tw=create_tween(); tw.tween_property(node,"scale",Vector3.ONE*target_s,0.45).set_trans(Tween.TRANS_BACK)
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
	var vig=ColorRect.new(); vig.set_anchors_preset(Control.PRESET_FULL_RECT); vig.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var vsh=Shader.new(); vsh.code="shader_type canvas_item; void fragment(){ vec2 uv = UV - 0.5; float d = length(uv*vec2(1.25,1.0)); float v = smoothstep(0.52,0.92,d); COLOR = vec4(0.16,0.1,0.22, v*0.34); }"
	var vm=ShaderMaterial.new(); vm.shader=vsh; vig.material=vm; ui.add_child(vig)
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
	show_card(find_card("Campo agricolo"))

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
			var now=Time.get_ticks_msec()
			if now-last_hover_sfx>140: last_hover_sfx=now; play_sfx("hover",-14.0)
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
				play_sfx("click",-8.0)
				selected_hand=idx; show_card(players[0].hand[idx]); log_msg("Selezionata %s: clicca una tua lane"%c.name))
		hand_layer.add_child(tr)
	if players[0].life<=0 or players[1].life<=0:
		if not game_over: play_sfx("victory" if players[1].life<=0 else "defeat",-4.0)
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
			st.trap=card; var n=build_magic_node(card); n.position=lane_pos(0,lane)+Vector3(3.4,0.15,2.6); add_child(n); done=true
		else: log_msg("Massimo 1 trappola per terreno")
	elif card.kind.begins_with("Magia"):
		done=true; resolve_magic(0,card,lane)
		var mn=build_magic_node(card); mn.position=lane_pos(0,lane)+Vector3(3.4,0.15,2.6); add_child(mn)
		burst(self,mn.position+Vector3(0,1.3,0),Color(EL_COLORS[identity(card)[0]].r,EL_COLORS[identity(card)[0]].g,EL_COLORS[identity(card)[0]].b,0.95),40)
		if card.kind!="Magia oggetto":
			var mtw=create_tween(); mtw.tween_interval(1.6); mtw.tween_property(mn,"scale",Vector3(0.01,0.01,0.01),0.4); mtw.tween_callback(mn.queue_free)
	if done:
		if card.kind.begins_with("Magia trappola"): play_sfx("trap")
		elif card.kind.begins_with("Magia"): play_sfx("magic")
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
					play_sfx("damage")
					if cr.card.name=="Grande uomo verdura": gain_res(side,"vegetali",5)
					lane.creatures.erase(cr); cr.node.queue_free(); log_msg(cr.card.name+" va al cimitero")
			for s in lane.structures.duplicate():
				if s.hits>=s.max_hits:
					play_sfx("destroy",-4.0)
					lane.structures.erase(s); s.node.queue_free(); log_msg(s.card.name+" distrutta")
	refresh_ui()

func attack_lane(cr,lane):
	if cr.sick: log_msg("Malessere da evocazione"); return
	if cr.attacked: log_msg("Ha gia' attaccato"); return
	if cr.covered_by: log_msg("Creatura coperta non attacca"); return
	cr.attacked=true
	play_sfx("attack")
	burst(self,cr.node.position+Vector3(0,1.2,0),Color(1,0.86,0.5,0.95),30)
	particles(cr.node,Vector3(0,1.0,0),Color(1,0.8,0.45,0.9),26,0.5,0.5,0.06)
	var start=cr.node.position
	var target=lane_pos(1,lane)+Vector3(0,0.4,0)
	var tw=create_tween()
	tw.tween_property(cr.node,"position",target,0.38).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func(): resolve_attack(cr,lane))
	tw.tween_property(cr.node,"position",start,0.38).set_trans(Tween.TRANS_QUAD)

func resolve_attack(cr,lane):
	play_sfx("impact",-5.0)
	burst(self,lane_pos(1,lane)+Vector3(0,1.3,0),Color(1,0.62,0.42,0.95),42)
	var st=players[1].lanes[lane]
	# trap trigger, cannot respond with quick magic
	if st and st.trap:
		play_sfx("trap",-4.0)
		log_msg("Trappola rivelata: "+st.trap.name+" (niente Magie rapide in risposta)")
		if st.trap.name=="Semitrappola": cr.hp-=cr.hp
		else: cr.sick=true
		st.trap=null; check_deaths(); return
	var defenders=[]
	if st:
		for d in st.creatures: if not d.covered_by: defenders.append(d)
	if defenders.is_empty():
		play_sfx("damage")
		players[1].life-=cr.atk; log_msg("%s colpisce direttamente per %d"%[cr.card.name,cr.atk])
	else:
		var d=defenders[0]; d.hp-=cr.atk; cr.hp-=d.atk
		log_msg("%s attacca %s: danno reciproco"%[cr.card.name,d.card.name])
		update_stat(d); update_stat(cr)
	check_deaths(); refresh_ui()

func advance_phase():
	if game_over: return
	play_sfx("phase",-8.0)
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
				drag_creature=p.ref; play_sfx("drag",-10.0)
			else:
				drag_creature=null
		else:
			if drag_creature and dragging:
				# drop: near own structure?
				var p=pick_at(event.position)
				if p and p.kind=="Struttura" and p.side==0 and moves_left>0:
					drag_creature.covered_by=p.ref; p.ref.covered.append(drag_creature)
					drag_creature.node.position=p.node.position+Vector3(0,0.25,0.9)
					drag_creature.node.scale=Vector3(1.05,1.05,1.05); moves_left-=1; play_sfx("cover")
					log_msg(drag_creature.card.name+" coperta in "+p.ref.card.name)
				else:
					var st=players[0].lanes[drag_creature.lane]
					var idx=st.creatures.find(drag_creature)
					drag_creature.node.position=lane_pos(0,drag_creature.lane)+Vector3(-2.7+idx*2.5,0.15,1.15)
				drag_creature=null; dragging=false; refresh_ui(); return
			handle_click(event.position)
	elif event is InputEventMouseMotion and drag_creature and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		if event.position.distance_to(drag_start)>18:
			dragging=true
			var from=cam.project_ray_origin(event.position); var dir=cam.project_ray_normal(event.position)
			if abs(dir.y)>0.001:
				var t=(0.6-from.y)/dir.y; var pos=from+dir*t
				drag_creature.node.position=Vector3(clamp(pos.x,-17,17),0.6,clamp(pos.z,-10,10))

func handle_click(pos):
	if turn_owner!=0 or game_over: return
	play_sfx("click",-12.0)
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
			play_sfx("impact")
			selected_attacker.attacked=true; p.ref.hits+=1
			log_msg("Colpo alla struttura %s (%d/%d)"%[p.ref.card.name,p.ref.hits,p.ref.max_hits])
			selected_attacker=null; check_deaths(); return
	if selected_attacker and phase_idx==6:
		var la=lane_at(pos); var lane=la/10; var side=la%10
		if side==1:
			attack_lane(selected_attacker,lane); selected_attacker=null
