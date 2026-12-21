extends Node
# Multiplayer 1v1 Paesaggio: host autoritativo ENet, stanze a codice.
# Codice stanza = IP:porta dell'host codificati (LAN / IP pubblico con port forwarding).
# Nessun matchmaking globale: senza server pubblico/relay non esiste una lista stanze mondiale.
var game=null
var is_host=false
var active=false
var started=false
var room_code=""
var port=24567
var peer_id=0
var my_deck=[]        # nomi carte mazzo scelto
var my_terrain=""     # terreno iniziale scelto
var remote_deck=[]
var remote_terrain=""
var my_ready=false
var remote_ready=false
var lobby_layer=null
var status_label=null
var code_label=null
var deck_option=null
var terrain_option=null
var test_role=""      # "" | host | client (test automatizzato)
var test_done=false
var last_snapshot=null
var pending_choice=null  # host: opzioni in attesa dal client

func setup(g):
	game=g
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.connection_failed.connect(func(): set_status("Connessione fallita: codice/IP non raggiungibile (LAN o port forwarding UDP %d)."%port))
	multiplayer.server_disconnected.connect(func(): set_status("Host disconnesso."))

# ---------- codice stanza ----------
func encode_code(ip,p):
	var parts=ip.split(".")
	if parts.size()!=4: return ""
	var n=(int(parts[0])<<24)|(int(parts[1])<<16)|(int(parts[2])<<8)|int(parts[3])
	var alpha="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
	var s=""
	var v=n
	for i in 7:
		s=alpha[v%32]+s; v=v/32
	return s+"-"+str(p)

func decode_code(code):
	code=code.strip_edges().to_upper().replace(" ","")
	var bits=code.split("-")
	if bits.size()<1: return {}
	var alpha="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
	var v=0
	for ch in bits[0]:
		var i=alpha.find(ch)
		if i<0: return {}
		v=v*32+i
	var ip="%d.%d.%d.%d"%[(v>>24)&255,(v>>16)&255,(v>>8)&255,v&255]
	var p=int(bits[1]) if bits.size()>1 and bits[1].is_valid_int() else port
	return {"ip":ip,"port":p}

func local_ip():
	for a in IP.get_local_addresses():
		if a.begins_with("192.168.") or a.begins_with("10.") or a.begins_with("172."):
			return a
	return "127.0.0.1"

# ---------- UI lobby ----------
func show_lobby():
	if lobby_layer: lobby_layer.queue_free()
	lobby_layer=CanvasLayer.new(); lobby_layer.layer=50; add_child(lobby_layer)
	var bg=ColorRect.new(); bg.color=Color(0.08,0.1,0.16,0.96); bg.set_anchors_preset(Control.PRESET_FULL_RECT); lobby_layer.add_child(bg)
	var vb=VBoxContainer.new(); vb.position=Vector2(460,40); vb.size=Vector2(1000,1000)
	vb.add_theme_constant_override("separation",12); lobby_layer.add_child(vb)
	var title=Label.new(); title.text="MULTIPLAYER 1v1 — STANZE A CODICE"; title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size",52); title.add_theme_color_override("font_color",Color(1,0.92,0.7)); vb.add_child(title)
	var info=Label.new(); info.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART; info.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	info.text="Crea una stanza e dai il codice all'amico, oppure entra col suo codice. Direttamente P2P, niente server e niente costi: il gioco prova ad aprire la porta sul router dell'host con UPnP automatico. Se UPnP non passa: port forwarding manuale UDP %d, oppure codice IPv6. Con CGNAT dell'operatore la connessione diretta puo' non passare proprio."%port
	info.add_theme_font_size_override("font_size",24); info.add_theme_color_override("font_color",Color(0.9,0.88,0.8)); vb.add_child(info)
	# selezione mazzo: salvato dal deckbuilder o uno dei 6 starter finali (5 elementi + Omini)
	var dl=Label.new(); dl.text="Il tuo mazzo:"; dl.add_theme_font_size_override("font_size",28); vb.add_child(dl)
	deck_option=OptionButton.new(); deck_option.custom_minimum_size=Vector2(1000,64); deck_option.add_theme_font_size_override("font_size",28)
	if game.custom_deck_names.size()==30: deck_option.add_item("Mazzo salvato dal deckbuilder (30 carte)",0)
	var starter_ids={"Botanico":10,"Mente":11,"Sangue":12,"Luce":13,"Meccanico":14,"Omini":15}
	for e in ["Botanico","Mente","Sangue","Luce","Meccanico","Omini"]:
		deck_option.add_item("Starter %s (30 carte, terreno %s)"%[e,game.STARTER_DECKS[e].terrain],starter_ids[e])
	if game.STARTER_DECKS.has(game.chosen_starter):
		for i in deck_option.item_count:
			if deck_option.get_item_id(i)==starter_ids[game.chosen_starter]: deck_option.select(i)
	vb.add_child(deck_option)
	var tl=Label.new(); tl.text="Terreno iniziale:"; tl.add_theme_font_size_override("font_size",28); vb.add_child(tl)
	terrain_option=OptionButton.new(); terrain_option.custom_minimum_size=Vector2(1000,64); terrain_option.add_theme_font_size_override("font_size",28)
	vb.add_child(terrain_option)
	deck_option.item_selected.connect(func(_i): refresh_terrain_options())
	refresh_terrain_options()
	var hb=HBoxContainer.new(); hb.add_theme_constant_override("separation",24); vb.add_child(hb)
	var create_b=Button.new(); create_b.text="CREA STANZA"; create_b.custom_minimum_size=Vector2(488,92); create_b.add_theme_font_size_override("font_size",36)
	create_b.pressed.connect(create_room); hb.add_child(create_b)
	var join_b=Button.new(); join_b.text="ENTRA CON CODICE"; join_b.custom_minimum_size=Vector2(488,92); join_b.add_theme_font_size_override("font_size",36)
	join_b.pressed.connect(func(): join_room(code_input.text)); hb.add_child(join_b)
	code_input=LineEdit.new(); code_input.placeholder_text="Codice stanza (es. ABCDEFG-24567) oppure IP:porta"
	code_input.custom_minimum_size=Vector2(1000,72); code_input.add_theme_font_size_override("font_size",32); vb.add_child(code_input)
	code_label=Label.new(); code_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	code_label.add_theme_font_size_override("font_size",44); code_label.add_theme_color_override("font_color",Color(0.6,1,0.7)); vb.add_child(code_label)
	ready_b=Button.new(); ready_b.text="PRONTO"; ready_b.custom_minimum_size=Vector2(1000,92); ready_b.add_theme_font_size_override("font_size",38)
	ready_b.disabled=true; ready_b.pressed.connect(set_ready); vb.add_child(ready_b)
	status_label=Label.new(); status_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART; status_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	status_label.add_theme_font_size_override("font_size",27); status_label.add_theme_color_override("font_color",Color(1,0.95,0.8)); vb.add_child(status_label)
	var back=Button.new(); back.text="← MENU"; back.custom_minimum_size=Vector2(1000,72); back.add_theme_font_size_override("font_size",30)
	back.pressed.connect(func(): close_net(); lobby_layer.queue_free(); lobby_layer=null; game.show_main_menu()); vb.add_child(back)
	set_status("Scegli mazzo e terreno, poi crea o entra in una stanza.")

var code_input=null
var ready_b=null

func set_status(s):
	if status_label: status_label.text=s
	print("[MP] ",s)

func chosen_deck_names():
	var id=deck_option.get_selected_id() if deck_option else 11
	if id==0 and game.custom_deck_names.size()==30: return game.custom_deck_names.duplicate()
	var starter_by_id={10:"Botanico",11:"Mente",12:"Sangue",13:"Luce",14:"Meccanico",15:"Omini"}
	if starter_by_id.has(id): return game.starter_deck_names(starter_by_id[id])
	return game.starter_deck_names("Mente")

func refresh_terrain_options():
	if not terrain_option: return
	terrain_option.clear()
	var seen=[]
	for n in chosen_deck_names():
		var c=game.find_card(n)
		if c and c.kind=="Terreno" and not seen.has(n):
			seen.append(n); terrain_option.add_item(n)
	# preseleziona il terreno iniziale dello starter scelto
	var id=deck_option.get_selected_id() if deck_option else 11
	var starter_by_id={10:"Botanico",11:"Mente",12:"Sangue",13:"Luce",14:"Meccanico",15:"Omini"}
	if starter_by_id.has(id):
		var want=game.STARTER_DECKS[starter_by_id[id]].terrain
		for i in terrain_option.item_count:
			if terrain_option.get_item_text(i)==want: terrain_option.select(i)

func capture_selection():
	my_deck=chosen_deck_names()
	my_terrain=terrain_option.get_item_text(terrain_option.selected) if terrain_option and terrain_option.item_count>0 else ""
	if my_terrain=="":
		for n in my_deck:
			var c=game.find_card(n)
			if c and c.kind=="Terreno": my_terrain=n; break

func create_room():
	capture_selection()
	var peer=ENetMultiplayerPeer.new()
	var err=peer.create_server(port,1)
	if err!=OK: set_status("Impossibile aprire la stanza sulla porta %d (errore %d)."%[port,err]); return
	multiplayer.multiplayer_peer=peer
	is_host=true; active=true; peer_id=1
	room_code=encode_code(local_ip(),port)
	if code_label: code_label.text="CODICE STANZA (LAN): "+room_code
	set_status("Stanza creata in LAN. Provo UPnP per aprire la porta sul router...")
	try_upnp()
	if ready_b: ready_b.disabled=false

func join_room(code):
	capture_selection()
	var ip=""; var p=port
	code=code.strip_edges()
	if code.begins_with("[") and code.contains("]:"):
		ip=code.substr(1,code.find("]")-1); p=int(code.substr(code.find("]:")+2))
	elif code.contains(":") and code.split(":")[0].split(".").size()==4:
		ip=code.split(":")[0]; p=int(code.split(":")[1])
	else:
		var d=decode_code(code)
		if d.is_empty(): set_status("Codice non valido."); return
		ip=d.ip; p=d.port
	var peer=ENetMultiplayerPeer.new()
	var err=peer.create_client(ip,p)
	if err!=OK: set_status("Connessione impossibile verso %s:%d (errore %d)."%[ip,p,err]); return
	multiplayer.multiplayer_peer=peer
	is_host=false; active=true
	set_status("Connessione a %s:%d ..."%[ip,p])

func close_net():
	cleanup_upnp()
	if multiplayer.multiplayer_peer: multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer=null
	active=false; started=false; my_ready=false; remote_ready=false

func _on_connected():
	peer_id=multiplayer.get_unique_id()
	set_status("Connesso all'host. Premi PRONTO quando hai scelto mazzo e terreno.")
	if ready_b: ready_b.disabled=false
	rpc_id(1,"rpc_hello",my_deck,my_terrain)

func _on_peer_connected(id):
	peer_id=id
	set_status("Secondo giocatore connesso! Premi PRONTO.")
	if ready_b: ready_b.disabled=false
	rpc_id(id,"rpc_hello",my_deck,my_terrain)

func _on_peer_disconnected(_id):
	set_status("L'altro giocatore si e' disconnesso.")
	game.log_msg("🌐 Multiplayer: l'altro giocatore si e' disconnesso")

@rpc("any_peer","reliable")
func rpc_hello(deck,terrain):
	remote_deck=deck; remote_terrain=terrain
	set_status("Avversario connesso con mazzo di %d carte, terreno iniziale %s. Premi PRONTO."%[deck.size(),terrain])

func set_ready():
	capture_selection()
	my_ready=true
	if ready_b: ready_b.text="PRONTO ✓ (in attesa dell'avversario)"; ready_b.disabled=true
	if is_host:
		if remote_ready: start_match()
		else: set_status("Sei pronto. In attesa che l'avversario prema PRONTO...")
	else:
		rpc_id(1,"rpc_ready",my_deck,my_terrain)
		set_status("Sei pronto. In attesa dell'host...")

@rpc("any_peer","reliable")
func rpc_ready(deck,terrain):
	remote_deck=deck; remote_terrain=terrain; remote_ready=true
	if is_host and my_ready: start_match()
	elif is_host: set_status("L'avversario e' pronto! Premi PRONTO per iniziare.")

# ---------- partita: host autoritativo ----------
func start_match():
	if started: return
	started=true
	game.mp_mode=true; game.mp_is_host=true
	game.mp_decks=[my_deck,remote_deck]
	game.mp_terrains=[my_terrain,remote_terrain]
	if lobby_layer: lobby_layer.queue_free(); lobby_layer=null
	game.boot_mode="game"
	game.new_game_mp()
	game.log_msg("🌐 Partita multiplayer iniziata: tu sei l'host (primo giocatore).")
	send_snapshot()
	if test_role=="host": run_test_host()

@rpc("authority","reliable")
func rpc_start():
	started=true
	game.mp_mode=true; game.mp_is_host=false
	if lobby_layer: lobby_layer.queue_free(); lobby_layer=null
	game.boot_mode="game"
	game.log_msg("🌐 Partita multiplayer iniziata: sei il secondo giocatore (+1 carta).")

# snapshot serializzato, prospettiva del client (client = side 0 a schermo)
func snapshot_for_client():
	var ps=[]
	for local in 2:
		var side=1-local  # local 0 = client = host side 1
		var p=game.players[side]
		var lanes=[]
		for li in 3:
			var st=p.lanes[li]
			if not st: lanes.append(null); continue
			var structs=[]
			for s in st.structures:
				var covered_idx=[]
				for cr in s.covered: covered_idx.append(st.creatures.find(cr))
				structs.append({"name":s.card.name,"hits":s.hits,"max_hits":s.max_hits,"level":s.get("level",1),"controllo":s.get("controllo",0),"covered_idx":covered_idx})
			var cres=[]
			for cr in st.creatures:
				cres.append({"name":cr.card.name,"hp":cr.hp,"atk":cr.atk,"max_hp":cr.max_hp,"counters":cr.counters,"sick":cr.sick,"attacked":cr.attacked,"covered":cr.covered_by!=null,"depressed":cr.get("depressed",false),"pacified":cr.get("pacified",false),"furiosa":cr.get("furiosa",false),"studiato":cr.get("studiato",false),"transcendence":cr.get("transcendence",false),"token":cr.get("token",false),"scudo":cr.get("scudo",0),"drenaggio":cr.get("drenaggio",false),"patto_sangue":cr.get("patto_sangue",false),"imprigionato":cr.get("imprigionato",false),"covered_turns":cr.get("covered_turns",0),"incorruptible":cr.get("incorruptible",false),"indestructible":cr.get("indestructible",false) or (game.is_indestructible(cr) if game.has_method("is_indestructible") else false),"suspended":int(cr.get("suspended",0)),"duplicazione":cr.get("duplicazione",false),"akranos_turns":int(cr.get("akranos_turns",0)),"indestructible_until":int(cr.get("indestructible_until",-1)),"plasmic":cr.get("plasmic",false),"plasmic_used_global":int(cr.get("plasmic_used_global",-1)),"clone_of":cr.get("clone_of",""),"salute":cr.get("salute",false),"miracolo_until":int(cr.get("miracolo_until",-1)),"miracolo_card_name":(cr.miracolo_card.name if cr.get("miracolo_card",null)!=null else ""),"temp_atk":int(cr.get("temp_atk",0)),"temp_hp":int(cr.get("temp_hp",0)),"buff_atk":int(cr.get("buff_atk",0)),"buff_hp":int(cr.get("buff_hp",0)),"buff_until":int(cr.get("buff_until",-1)),"form":cr.get("form",cr.card.name),"uid":int(cr.get("uid",-1)),"perm_atk":int(cr.get("perm_atk",0)),"perm_hp":int(cr.get("perm_hp",0)),"wb_double":cr.get("wb_double",false),"double_strike":cr.get("double_strike",false),"kryo_marked_by":int(cr.get("kryo_marked_by",-1)),"kryo_control_used":cr.get("kryo_control_used",false),"control_until":int(cr.get("control_until",-1)),"control_return_side":(1-int(cr.get("control_return_side",-1)) if int(cr.get("control_return_side",-1))>=0 else -1),"control_return_lane":int(cr.get("control_return_lane",-1)),"prion":int(cr.get("prion",0)),"ossessione":cr.get("ossessione",false),"risveglio":cr.get("risveglio",false),"comitato_uids":cr.get("comitato_uids",[]).duplicate()})
			var ench=[]
			for e in st.get("enchantments",[]): ench.append({"name":e.card.name,"turns":e.get("turns",0)})
			lanes.append({"card":st.card.name,"age":st.age,"sangue":st.get("sangue",0),"protected_turn":int(st.get("protected_turn",-1)),"fede_stage":st.get("fede_stage",""),"fede_turns":int(st.get("fede_turns",0)),"fede_last_destruction":int(st.get("fede_last_destruction",-99)),"mine_counters":int(st.get("mine_counters",0)),
				"trap":(st.trap.name if (st.trap and local==0) else ("__coperta__" if st.trap else "")),
				"traps_n":st.traps.size(),"structures":structs,"creatures":cres,"enchantments":ench})
		var objs=[]
		for o in p.objects: objs.append({"name":o.card.name,"accumulo":o.get("accumulo",0),"memoria":o.get("memoria",0),"token":o.get("token",false),"used_global":int(o.get("used_global",-1)),"last_mode":int(o.get("last_mode",0))})
		ps.append({"life":p.life,"mana":p.mana,"vegetali":p.vegetali,"ingranaggi":p.ingranaggi,"conoscenza":p.conoscenza,
			"hand":(p.hand.map(func(c): return c.name) if local==0 else []),"hand_n":p.hand.size(),"deck_n":p.deck.size(),
			"graveyard":p.graveyard.map(func(c): return c.name),"esilio":p.esilio.map(func(c): return c.name if c is Dictionary else str(c)),
			"objects":objs,"lanes":lanes,"lost_life_this_turn":game.lost_life_this_turn(side),"terremoto":game.terremoto_prod[side]})
	return {"players":ps,"global_turn":game.global_turn,"turn_owner":1-game.turn_owner,"phase_idx":game.phase_idx,"turn_num":game.turn_num,
		"moves_left":game.moves_left,"game_over":game.game_over,"pending_target":not game.pending_target.is_empty(),"log":game.log_queue.slice(max(0,game.log_queue.size()-14))}

func send_snapshot():
	if not is_host or not started: return
	if peer_id>1: rpc_id(peer_id,"rpc_snapshot",snapshot_for_client())

@rpc("authority","reliable")
func rpc_snapshot(snap):
	last_snapshot=snap
	if not started: rpc_start()
	game.apply_mp_snapshot(snap)
	if test_role=="client" and not test_done: run_test_client(snap)

# intenti client -> host
func client_intent(action):
	if is_host: return
	rpc_id(1,"rpc_intent",action)

@rpc("any_peer","reliable")
func rpc_intent(action):
	if not is_host or not started: return
	game.mp_execute_intent(action)
	send_snapshot()

# scelte remote: host chiede, client risponde con indice
func ask_remote_choice(title,options):
	pending_choice=options
	var labels=[]
	for o in options:
		labels.append({"label":o.label,"icon":o.get("icon","✦"),"card":(o.card.name if o.has("card") and o.card else "")})
	rpc_id(peer_id,"rpc_choice",title,labels)

@rpc("authority","reliable")
func rpc_choice(title,labels):
	var opts=[]
	for i in labels.size():
		var idx=i
		opts.append({"label":labels[i].label,"icon":labels[i].icon,
			"card":(game.find_card(labels[i].card) if labels[i].card!="" else null),
			"action":func(): rpc_id(1,"rpc_choice_answer",idx)})
	game.show_choice_local(title,opts)

@rpc("any_peer","reliable")
func rpc_choice_answer(idx):
	if not is_host or pending_choice==null: return
	var opts=pending_choice; pending_choice=null
	if idx>=0 and idx<opts.size(): opts[idx].action.call()
	send_snapshot()

# ---------- test automatizzato due istanze ----------
func run_test_host():
	# host: gioca una carta se possibile, poi avanza fasi fino a passare il turno
	await get_tree().create_timer(0.6).timeout
	game.mp_test_host_act()
	send_snapshot()
	# aspetta fine partita o timeout: il client chiude il test
	for i in 240:
		await get_tree().create_timer(0.5).timeout
		if game.game_over:
			print("MP_TEST_HOST_GAME_OVER life0=",game.players[0].life," life1=",game.players[1].life)
			send_snapshot()
			await get_tree().create_timer(1.0).timeout
			get_tree().quit(0); return
	print("MP_TEST_HOST_TIMEOUT turn=",game.turn_num," owner=",game.turn_owner)
	get_tree().quit(3)

func run_test_client(snap):
	# client: quando e' il suo turno avanza le fasi; a partita finita verifica e chiude
	if snap.game_over:
		test_done=true
		print("MP_TEST_CLIENT_GAME_OVER life_me=",snap.players[0].life," life_opp=",snap.players[1].life)
		await get_tree().create_timer(0.5).timeout
		get_tree().quit(0); return
	if snap.turn_owner==0:
		await get_tree().create_timer(0.25).timeout
		# prova a giocare la prima carta giocabile in lane 0..2, poi avanza fase
		if snap.phase_idx in [5,7] and snap.players[0].hand.size()>0:
			client_intent({"type":"play","hand_idx":0,"lane":0,"target_side":0})
			await get_tree().create_timer(0.25).timeout
		client_intent({"type":"advance"})

var upnp=null
func try_upnp():
	# UPnP: chiede al router di inoltrare UDP port verso questo PC. Nessun servizio esterno.
	upnp=UPNP.new()
	var err=upnp.discover(2000,2,"InternetGatewayDevice")
	if err!=UPNP.UPNP_RESULT_SUCCESS:
		set_status("UPnP non disponibile sul router. In LAN usa il codice sopra. Via internet: port forwarding manuale UDP %d verso %s, oppure codice IPv6 qui sotto se il tuo operatore lo fornisce. Con CGNAT diretto puo' non passare."%[port,local_ip()])
		show_ipv6_code()
		return
	var ext=upnp.query_external_address()
	var map_err=upnp.add_port_mapping(port,port,"Paesaggio multiplayer","UDP",0)
	if map_err==UPNP.UPNP_RESULT_SUCCESS and ext!="":
		room_code=encode_code(ext,port)
		if code_label: code_label.text="CODICE STANZA (internet): "+room_code
		set_status("UPnP riuscito: porta UDP %d aperta sul router. Dai all'amico il codice internet qui sopra."%port)
	else:
		set_status("UPnP trovato ma apertura porta fallita (codice %d). Fallback: port forwarding manuale UDP %d verso %s, oppure IPv6. Con CGNAT diretto puo' non passare."%[map_err,port,local_ip()])
		show_ipv6_code()

func show_ipv6_code():
	for a in IP.get_local_addresses():
		if a.contains(":") and not a.begins_with("fe80") and a!="::1":
			if code_label: code_label.text="CODICE IPv6: ["+a+"]:"+str(port)
			set_status("Codice IPv6 pronto: l'amico lo incolla in ENTRA CON CODICE (serve IPv6 anche da lui e firewall che lascia passare UDP %d)."%port)
			return

func cleanup_upnp():
	if upnp: upnp.delete_port_mapping(port,"UDP")
