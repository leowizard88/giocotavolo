extends Control

const START_LIFE := 25
const LANES := 3
const STRUCTURE_CAPACITY := 2 # segnaposto da decidere
const MOVE_COST := 1 # segnaposto da decidere
const ELEMENTS := ["sangue", "luce", "meccanico", "mente", "botanico"]
const ELEMENT_SYMBOL := {"sangue": "✦", "luce": "☀", "meccanico": "⚙", "mente": "🌀", "botanico": "🌿"}

var players: Array = []
var current := 0
var turn_number := 1
var selected_hand := -1
var selected_creature: Dictionary = {}
var log_lines: Array[String] = []
var game_over := false

var root_box: VBoxContainer
var status_label: Label
var enemy_row: HBoxContainer
var player_row: HBoxContainer
var enemy_life_label: Label
var player_life_label: Label
var turn_label: Label
var mana_label: Label
var deck_label: Label
var lane_controls: Dictionary = {}
var dragging_idx := -1
var drag_button: Button = null
var drag_offset := Vector2.ZERO
var bg_rect: TextureRect
var elapsed := 0.0
var card_textures := {}
var hand_box: Control
var log_label: Label
var instruction_label: Label

func _ready() -> void:
	randomize()
	for kind in ["retro", "terrain", "structure", "creature", "trap", "quick"]:
		card_textures[kind] = load("res://assets/card_" + kind + ".jpg")
	
	_build_ui()
	_new_game()

func _process(delta: float) -> void:
	elapsed += delta
	if bg_rect != null:
		var zoom := 1.04 + sin(elapsed * 0.12) * 0.025
		bg_rect.scale = Vector2(zoom, zoom)
		bg_rect.position = Vector2(sin(elapsed * 0.07) * 18.0 - 30.0, cos(elapsed * 0.09) * 10.0 - 18.0)
	var pulse := 1.0 + sin(elapsed * 3.2) * 0.07
	if enemy_life_label != null:
		enemy_life_label.scale = Vector2(pulse, pulse)
	if player_life_label != null:
		player_life_label.scale = Vector2(pulse, pulse)
	if mana_label != null:
		mana_label.modulate.a = 0.78 + sin(elapsed * 4.0) * 0.22
	if turn_label != null:
		turn_label.modulate.a = 0.82 + sin(elapsed * 2.4) * 0.18
	if deck_label != null:
		deck_label.rotation_degrees = sin(elapsed * 1.4) * 1.6
	if hand_box != null:
		var i := 0
		for child in hand_box.get_children():
			if child is Button and child != drag_button and child.z_index < 50 and child.has_meta("base_pos"):
				var base_pos: Vector2 = child.get_meta("base_pos")
				var base_rot: float = child.get_meta("base_rot")
				if true:
					child.position = base_pos + Vector2(0, sin(elapsed * 2.3 + float(i) * 0.85) * 2.5)
					child.rotation_degrees = base_rot + sin(elapsed * 1.7 + float(i)) * 1.4
			i += 1
	# Campi tuoi pulsano quando stai trascinando o hai selezionato una carta.
	var highlight := dragging_idx >= 0 or selected_hand >= 0
	for lane in LANES:
		var panel: Control = lane_controls.get("0:" + str(lane), null)
		if panel != null:
			panel.modulate = Color(1.12, 1.12, 1.05) if highlight and sin(elapsed * 6.0) > 0.0 else Color.WHITE

func _build_ui() -> void:
	bg_rect = TextureRect.new()
	var bg := bg_rect
	bg.texture = load("res://assets/background.jpg")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var shade := ColorRect.new()
	shade.color = Color(0.04, 0.06, 0.05, 0.38)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 22)
	margin.add_theme_constant_override("margin_right", 22)
	margin.add_theme_constant_override("margin_top", 16)
	margin.add_theme_constant_override("margin_bottom", 16)
	add_child(margin)
	var outer := HBoxContainer.new()
	outer.add_theme_constant_override("separation", 22)
	margin.add_child(outer)
	root_box = VBoxContainer.new()
	root_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root_box.add_theme_constant_override("separation", 10)
	outer.add_child(root_box)
	# Sidebar notifiche a destra, come nello schizzo.
	var sidebar := PanelContainer.new()
	sidebar.custom_minimum_size = Vector2(340, 0)
	sidebar.add_theme_stylebox_override("panel", _style(Color(0.08, 0.09, 0.12), Color(0.45, 0.42, 0.35), 14, 2))
	outer.add_child(sidebar)
	var side_box := VBoxContainer.new()
	sidebar.add_child(side_box)
	var side_title := Label.new()
	side_title.text = "NOTIFICHE"
	side_title.add_theme_font_size_override("font_size", 20)
	side_title.add_theme_color_override("font_color", Color(0.95, 0.85, 0.55))
	side_box.add_child(side_title)
	log_label = Label.new()
	log_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	log_label.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_label.add_theme_font_size_override("font_size", 17)
	side_box.add_child(log_label)
	status_label = Label.new()
	side_box.add_child(status_label)
	instruction_label = Label.new()
	instruction_label.add_theme_color_override("font_color", Color(0.75, 0.9, 1.0))
	side_box.add_child(instruction_label)
	# Cuore nemico.
	enemy_life_label = Label.new()
	enemy_life_label.add_theme_font_size_override("font_size", 28)
	enemy_life_label.add_theme_color_override("font_color", Color(0.95, 0.45, 0.45))
	root_box.add_child(enemy_life_label)
	enemy_row = HBoxContainer.new()
	enemy_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	enemy_row.custom_minimum_size = Vector2(0, 235)
	enemy_row.add_theme_constant_override("separation", 4)
	root_box.add_child(enemy_row)
	player_row = HBoxContainer.new()
	player_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	player_row.custom_minimum_size = Vector2(0, 235)
	player_row.add_theme_constant_override("separation", 4)
	root_box.add_child(player_row)
	var mid := HBoxContainer.new()
	root_box.add_child(mid)
	player_life_label = Label.new()
	player_life_label.add_theme_font_size_override("font_size", 28)
	player_life_label.add_theme_color_override("font_color", Color(0.95, 0.45, 0.45))
	mid.add_child(player_life_label)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.add_child(spacer)
	turn_label = Label.new()
	turn_label.add_theme_font_size_override("font_size", 22)
	mid.add_child(turn_label)
	# Basso: mazzo, mano a ventaglio, mana e controlli.
	var bottom := HBoxContainer.new()
	bottom.custom_minimum_size = Vector2(0, 245)
	bottom.add_theme_constant_override("separation", 18)
	root_box.add_child(bottom)
	deck_label = Label.new()
	deck_label.custom_minimum_size = Vector2(170, 238)
	deck_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	deck_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	deck_label.add_theme_font_size_override("font_size", 24)
	deck_label.pivot_offset = Vector2(97, 135)
	var deck_style := StyleBoxTexture.new()
	deck_style.texture = card_textures["retro"]
	deck_label.add_theme_stylebox_override("normal", deck_style)
	deck_label.add_theme_color_override("font_shadow_color", Color.BLACK)
	deck_label.add_theme_constant_override("shadow_offset_x", 2)
	deck_label.add_theme_constant_override("shadow_offset_y", 2)
	bottom.add_child(deck_label)
	hand_box = Control.new()
	hand_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hand_box.custom_minimum_size = Vector2(700, 245)
	hand_box.clip_contents = false
	bottom.add_child(hand_box)
	var right_controls := VBoxContainer.new()
	right_controls.custom_minimum_size = Vector2(210, 0)
	bottom.add_child(right_controls)
	mana_label = Label.new()
	mana_label.add_theme_font_size_override("font_size", 28)
	mana_label.add_theme_color_override("font_color", Color(0.55, 0.80, 1.0))
	right_controls.add_child(mana_label)
	_add_button(right_controls, "Fine turno", _on_end_turn)
	_add_button(right_controls, "Nascondi / Esci", _on_toggle_hide)
	_add_button(right_controls, "Nuova partita", _new_game)

func _style(bg: Color, border: Color, radius: int = 10, width: int = 2) -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	st.bg_color = bg
	st.border_color = border
	st.set_border_width_all(width)
	st.set_corner_radius_all(radius)
	st.set_content_margin_all(10)
	st.shadow_color = Color(0, 0, 0, 0.45)
	st.shadow_size = 6
	st.shadow_offset = Vector2(0, 3)
	return st

func _paint_button(b: Button, bg: Color, border: Color) -> void:
	b.add_theme_stylebox_override("normal", _style(bg, border))
	b.add_theme_stylebox_override("hover", _style(bg.lightened(0.18), border.lightened(0.25)))
	b.add_theme_stylebox_override("pressed", _style(bg.darkened(0.15), border))
	b.add_theme_color_override("font_color", Color(0.96, 0.96, 0.92))
	b.add_theme_color_override("font_hover_color", Color.WHITE)

func _type_colors(card_type: String) -> Array:
	match card_type:
		"terrain": return [Color(0.13, 0.25, 0.16), Color(0.72, 0.78, 0.45)]
		"structure": return [Color(0.25, 0.19, 0.12), Color(0.85, 0.65, 0.35)]
		"creature": return [Color(0.28, 0.13, 0.14), Color(0.85, 0.50, 0.42)]
		"quick": return [Color(0.11, 0.19, 0.32), Color(0.55, 0.72, 0.95)]
		"trap": return [Color(0.23, 0.12, 0.30), Color(0.72, 0.55, 0.95)]
	return [Color(0.2, 0.2, 0.2), Color(0.7, 0.7, 0.7)]

func _add_button(parent: Container, text: String, fn: Callable) -> Button:
	var b := Button.new()
	b.text = text
	_paint_button(b, Color(0.16, 0.22, 0.32), Color(0.55, 0.75, 1.0))
	b.pressed.connect(fn)
	parent.add_child(b)
	return b

func _new_game() -> void:
	players = [_make_player("Tu"), _make_player("IA")]
	current = 0
	turn_number = 1
	selected_hand = -1
	selected_creature = {}
	game_over = false
	log_lines.clear()
	_draw_cards(players[0], 5)
	_draw_cards(players[1], 6) # secondo giocatore: +1 carta
	_ensure_opening_terrain(players[0])
	_ensure_opening_terrain(players[1])
	_log("Nuova partita. Vita 25. Il secondo giocatore ha pescato una carta extra.")
	_start_turn(0, false)
	_refresh()

func _empty_mana() -> Dictionary:
	return {"sangue": 0, "luce": 0, "meccanico": 0, "mente": 0, "botanico": 0}

func _total_mana(p: Dictionary) -> int:
	var total := 0
	for el in ELEMENTS:
		total += int(p["mana"][el])
	return total

func _can_pay(p: Dictionary, card: Dictionary) -> bool:
	var cost := int(card.get("cost", 0))
	var elem_cost := int(card.get("elem_cost", 0))
	var element := str(card.get("element", ""))
	if elem_cost > 0 and int(p["mana"].get(element, 0)) < elem_cost:
		return false
	return _total_mana(p) >= cost

func _pay(p: Dictionary, card: Dictionary) -> void:
	var cost := int(card.get("cost", 0))
	var elem_cost := int(card.get("elem_cost", 0))
	var element := str(card.get("element", ""))
	if elem_cost > 0:
		p["mana"][element] -= elem_cost
		cost -= elem_cost
	# Costo generico: paga prima con gli elementi non richiesti.
	for el in ELEMENTS:
		if cost <= 0:
			break
		if el == element:
			continue
		var take: int = min(cost, int(p["mana"][el]))
		p["mana"][el] -= take
		cost -= take
	if cost > 0 and element != "":
		p["mana"][element] -= cost

func _pay_generic(p: Dictionary, amount: int) -> bool:
	if _total_mana(p) < amount:
		return false
	_pay(p, {"cost": amount, "elem_cost": 0, "element": ""})
	return true

func _make_player(player_name: String) -> Dictionary:
	return {
		"name": player_name,
		"life": START_LIFE,
		"mana": _empty_mana(),
		"deck": _make_deck(),
		"hand": [],
		"terrains": [null, null, null],
		"creatures": [[], [], []],
	}

func _make_deck() -> Array:
	var deck: Array = []
	# 11 Terreni singleton, budget produzione 15: 9 base, 1 ricco, 1 maledetto.
	var terrain_data := [["Praterie", "botanico"], ["Bosco Basso", "botanico"], ["Collina Chiara", "luce"], ["Riva Lenta", "mente"], ["Strada Bianca", "luce"], ["Orto di Pietra", "meccanico"], ["Palude Scura", "sangue"], ["Vigna Vecchia", "botanico"], ["Cava Spenta", "meccanico"]]
	for td in terrain_data:
		deck.append({"type": "terrain", "name": td[0], "cost": 0, "prod": 1, "slots": 3, "tier": "base", "element": td[1]})
	deck.append({"type": "terrain", "name": "Terrazza d'Oro", "cost": 0, "prod": 2, "slots": 2, "tier": "ricco", "element": "luce"})
	deck.append({"type": "terrain", "name": "Pozzo Nero", "cost": 0, "prod": 3, "slots": 1, "tier": "maledetto", "element": "sangue"})
	# 6 Strutture singleton.
	var structures := [["Granaio", "botanico"], ["Torretta", "meccanico"], ["Serra", "botanico"], ["Cripta", "sangue"], ["Officina", "meccanico"], ["Altare", "luce"]]
	for sd in structures:
		deck.append({"type": "structure", "name": sd[0], "cost": 2, "elem_cost": 1, "element": sd[1], "capacity": STRUCTURE_CAPACITY})
	# 19 Creature, massimo 4 copie per tipo.
	_add_creatures(deck, "Maiale", 1, 1, 2, 0, 4, "botanico")
	_add_creatures(deck, "Guardiano", 2, 2, 3, 0, 4, "luce")
	_add_creatures(deck, "Bestia da Lane", 3, 3, 4, 0, 4, "sangue")
	_add_creatures(deck, "Colosso Stanco", 4, 4, 5, 1, 4, "meccanico")
	_add_creatures(deck, "Re Senza Terra", 5, 4, 6, 1, 3, "mente")
	# 4 Oggetti: 2 Rapidi, 2 Trappole.
	deck.append({"type": "quick", "name": "Scossa", "cost": 2, "elem_cost": 1, "element": "mente", "effect": "damage_strongest", "amount": 2})
	deck.append({"type": "quick", "name": "Rosario", "cost": 1, "elem_cost": 1, "element": "luce", "effect": "heal", "amount": 3})
	deck.append({"type": "trap", "name": "Confinamento", "cost": 2, "elem_cost": 1, "element": "sangue", "effect": "damage_attacker", "amount": 2})
	deck.append({"type": "trap", "name": "Filo Teso", "cost": 1, "elem_cost": 1, "element": "meccanico", "effect": "damage_attacker", "amount": 1})
	deck.shuffle()
	return deck

func _add_creatures(deck: Array, card_name: String, cost: int, atk: int, hp: int, upkeep: int, copies: int, element: String) -> void:
	for i in copies:
		deck.append({"type": "creature", "name": card_name, "cost": cost, "elem_cost": 1, "element": element, "atk": atk, "hp": hp, "upkeep": upkeep})

func _ensure_opening_terrain(p: Dictionary) -> void:
	for card in p["hand"]:
		if card["type"] == "terrain":
			return
	for i in p["deck"].size():
		if p["deck"][i]["type"] == "terrain":
			var terrain = p["deck"][i]
			p["deck"][i] = p["hand"][0]
			p["hand"][0] = terrain
			return

func _draw_cards(p: Dictionary, amount: int) -> void:
	for i in amount:
		if p["deck"].is_empty():
			p["life"] -= 1
			_log("%s non ha carte da pescare e perde 1 vita." % p["name"])
		else:
			p["hand"].append(p["deck"].pop_back())

func _start_turn(idx: int, draw_card: bool = true) -> void:
	current = idx
	var p: Dictionary = players[idx]
	if draw_card:
		_draw_cards(p, 1)
	# Produzione: i Terreni giocati in turni precedenti producono. Il mana non si accumula.
	p["mana"] = _empty_mana()
	for lane in LANES:
		var t = p["terrains"][lane]
		if t != null and t.get("ready", false):
			p["mana"][t["element"]] += int(t["prod"])
			if t["tier"] == "maledetto":
				p["life"] -= 1
				_log("%s: il Terreno maledetto produce 3 e fa perdere 1 vita." % p["name"])
		elif t != null:
			t["ready"] = true
	# Mantenimenti: se non puoi pagare, la creatura muore.
	for lane in LANES:
		var alive: Array = []
		for c in p["creatures"][lane]:
			var upkeep := int(c.get("upkeep", 0))
			if upkeep > 0:
				if _total_mana(p) >= upkeep:
					_pay_generic(p, upkeep)
					alive.append(c)
				else:
					_log("%s non paga il mantenimento di %s: muore." % [p["name"], c["name"]])
			else:
				alive.append(c)
		p["creatures"][lane] = alive
	_check_win()

func _end_turn_common(idx: int) -> void:
	var p: Dictionary = players[idx]
	if p["mana"] > 0:
		_log("%s brucia %d mana a fine turno." % [p["name"], p["mana"]])
	p["mana"] = _empty_mana()
	for lane in LANES:
		for c in p["creatures"][lane]:
			c["sick"] = false
			c["attacked"] = false

func _on_end_turn() -> void:
	if game_over or current != 0:
		return
	selected_hand = -1
	selected_creature = {}
	_end_turn_common(0)
	turn_number += 1
	_start_turn(1, true)
	_refresh()
	if not game_over:
		_ai_turn()
		_end_turn_common(1)
		_start_turn(0, true)
	_refresh()

func _play_hand_card(idx: int, lane: int) -> bool:
	var p: Dictionary = players[current]
	if idx < 0 or idx >= p["hand"].size():
		return false
	var card: Dictionary = p["hand"][idx]
	var cost := int(card.get("cost", 0))
	if not _can_pay(p, card):
		_log("Mana insufficiente o elemento sbagliato per %s." % card["name"])
		return false
	match card["type"]:
		"terrain":
			var old = p["terrains"][lane]
			if old != null:
				if not p["creatures"][lane].is_empty() or not old["structures"].is_empty() or old.get("trap", null) != null:
					_log("Non puoi sostituire un Terreno con creature, Strutture o Trappole nel lane.")
					return false
			var t := card.duplicate(true)
			t["structures"] = []
			t["trap"] = null
			t["ready"] = false
			p["terrains"][lane] = t
			_log("%s gioca Terreno %s nel lane %d." % [p["name"], card["name"], lane + 1])
		"structure":
			var t = p["terrains"][lane]
			if t == null:
				_log("Serve un Terreno per costruire una Struttura.")
				return false
			if t["structures"].size() >= int(t["slots"]):
				_log("Nessuno slot Struttura libero in questo Terreno.")
				return false
			t["structures"].append(card.duplicate(true))
			_log("%s costruisce %s nel lane %d." % [p["name"], card["name"], lane + 1])
		"creature":
			if p["terrains"][lane] == null:
				_log("Serve un Terreno nel lane per giocare una creatura.")
				return false
			var c := card.duplicate(true)
			c["max_hp"] = c["hp"]
			c["sick"] = true
			c["attacked"] = false
			c["hidden"] = false
			p["creatures"][lane].append(c)
			_log("%s gioca %s nel lane %d." % [p["name"], card["name"], lane + 1])
		"trap":
			var t = p["terrains"][lane]
			if t == null:
				_log("Serve un Terreno per posizionare una Trappola.")
				return false
			if t.get("trap", null) != null:
				_log("Massimo 1 Trappola per Terreno.")
				return false
			t["trap"] = card.duplicate(true)
			_log("%s posiziona una Trappola a faccia in giù nel lane %d." % [p["name"], lane + 1])
		"quick":
			_resolve_quick(current, card)
		_:
			return false
	_pay(p, card)
	p["hand"].remove_at(idx)
	selected_hand = -1
	_check_win()
	return true

func _resolve_quick(owner: int, card: Dictionary) -> void:
	var p: Dictionary = players[owner]
	var e: Dictionary = players[1 - owner]
	match card["effect"]:
		"heal":
			p["life"] += int(card["amount"])
			_log("%s gioca Rapido %s: recupera %d vita." % [p["name"], card["name"], card["amount"]])
		"damage_strongest":
			var best: Dictionary = {}
			for lane in LANES:
				for c in e["creatures"][lane]:
					if not c["hidden"] and (best.is_empty() or int(c["atk"]) > int(best["atk"])):
						best = c
			if best.is_empty():
				_log("%s gioca Rapido %s, ma non ci sono creature scoperte avversarie." % [p["name"], card["name"]])
			else:
				best["hp"] -= int(card["amount"])
				_log("%s gioca Rapido %s: %d danni a %s." % [p["name"], card["name"], card["amount"], best["name"]])
				_cleanup_dead()

func _uncovered_creatures(p: Dictionary, lane: int) -> Array:
	var out: Array = []
	for c in p["creatures"][lane]:
		if not c["hidden"]:
			out.append(c)
	return out

func _attack(attacker_owner: int, lane: int, attacker: Dictionary, target: Dictionary) -> void:
	if game_over:
		return
	var p: Dictionary = players[attacker_owner]
	var e: Dictionary = players[1 - attacker_owner]
	if attacker["sick"] or attacker["attacked"] or attacker["hidden"]:
		_log("Questa creatura non può attaccare ora.")
		return
	# Trappola nel lane difensore: scatta e non si può rispondere con un Rapido.
	var defending_terrain = e["terrains"][lane]
	if defending_terrain != null and defending_terrain.get("trap", null) != null:
		var trap: Dictionary = defending_terrain["trap"]
		defending_terrain["trap"] = null
		attacker["hp"] -= int(trap["amount"])
		_log("Trappola %s scatta nel lane %d: %d danni a %s. Nessuna risposta Rapida possibile." % [trap["name"], lane + 1, trap["amount"], attacker["name"]])
		_cleanup_dead()
		if attacker["hp"] <= 0:
			attacker["attacked"] = true
			return
	attacker["attacked"] = true
	if target.is_empty():
		if not _uncovered_creatures(e, lane).is_empty():
			_log("Non puoi attaccare il giocatore: ci sono creature scoperte nel lane.")
			attacker["attacked"] = false
			return
		e["life"] -= int(attacker["atk"])
		_log("%s attacca direttamente %s per %d." % [attacker["name"], e["name"], attacker["atk"]])
	else:
		if target["hidden"]:
			_log("Non puoi attaccare una creatura coperta in Struttura.")
			attacker["attacked"] = false
			return
		target["hp"] -= int(attacker["atk"])
		attacker["hp"] -= int(target["atk"])
		_log("%s attacca %s: danno reciproco." % [attacker["name"], target["name"]])
		_cleanup_dead()
	_check_win()

func _cleanup_dead() -> void:
	for p in players:
		for lane in LANES:
			var alive: Array = []
			for c in p["creatures"][lane]:
				if int(c["hp"]) > 0:
					alive.append(c)
				else:
					_log("%s muore." % c["name"])
			p["creatures"][lane] = alive

func _on_toggle_hide() -> void:
	if game_over or current != 0 or selected_creature.is_empty():
		return
	var lane := int(selected_creature["lane"])
	var creature: Dictionary = selected_creature["creature"]
	var p: Dictionary = players[0]
	if _total_mana(p) < MOVE_COST:
		_log("Serve 1 mana per entrare o uscire da una Struttura.")
		_refresh()
		return
	if creature["hidden"]:
		creature["hidden"] = false
		_pay_generic(p, MOVE_COST)
		_log("%s esce dalla Struttura e si scopre." % creature["name"])
	else:
		var t = p["terrains"][lane]
		if t == null or t["structures"].is_empty():
			_log("Nessuna Struttura in questo lane.")
			_refresh()
			return
		var hidden_count := 0
		for c in p["creatures"][lane]:
			if c["hidden"]:
				hidden_count += 1
		var capacity := 0
		for s in t["structures"]:
			capacity += int(s["capacity"])
		if hidden_count >= capacity:
			_log("Strutture piene in questo lane.")
			_refresh()
			return
		creature["hidden"] = true
		_pay_generic(p, MOVE_COST)
		_log("%s entra in Struttura e si copre. Il lane resta scoperto." % creature["name"])
	_refresh()

func _ai_turn() -> void:
	var p: Dictionary = players[1]
	var e: Dictionary = players[0]
	_log("Turno IA.")
	# Terreni.
	var i := 0
	while i < p["hand"].size():
		if p["hand"][i]["type"] == "terrain":
			var lane := -1
			for l in LANES:
				if p["terrains"][l] == null:
					lane = l
					break
			if lane >= 0 and _play_hand_card(i, lane):
				continue
		i += 1
	# Strutture e Trappole semplici.
	i = 0
	while i < p["hand"].size():
		var card: Dictionary = p["hand"][i]
		if card["type"] in ["structure", "trap"] and _can_pay(p, card):
			var done := false
			for lane in LANES:
				if _play_hand_card(i, lane):
					done = true
					break
			if done:
				continue
		i += 1
	# Creature: più costose prima, lane avversario scoperto preferito.
	while true:
		var best_idx := -1
		var best_cost := -1
		for idx in p["hand"].size():
			var card: Dictionary = p["hand"][idx]
			if card["type"] == "creature" and _can_pay(p, card) and int(card["cost"]) > best_cost:
				best_idx = idx
				best_cost = int(card["cost"])
		if best_idx < 0:
			break
		var lane_choice := -1
		for lane in LANES:
			if p["terrains"][lane] != null and _uncovered_creatures(e, lane).is_empty():
				lane_choice = lane
				break
		if lane_choice < 0:
			for lane in LANES:
				if p["terrains"][lane] != null:
					lane_choice = lane
					break
		if lane_choice < 0 or not _play_hand_card(best_idx, lane_choice):
			break
	# Attacchi.
	for lane in LANES:
		var attackers: Array = p["creatures"][lane].duplicate()
		for a in attackers:
			if game_over:
				return
			if a["sick"] or a["attacked"] or a["hidden"] or int(a["hp"]) <= 0:
				continue
			var targets := _uncovered_creatures(e, lane)
			if targets.is_empty():
				_attack(1, lane, a, {})
			else:
				var target: Dictionary = targets[0]
				for t in targets:
					if int(t["hp"]) <= int(a["atk"]):
						target = t
						break
				_attack(1, lane, a, target)

func _check_win() -> void:
	if players[0]["life"] <= 0 and players[1]["life"] <= 0:
		game_over = true
		_log("Pareggio.")
	elif players[1]["life"] <= 0:
		game_over = true
		_log("Hai vinto.")
	elif players[0]["life"] <= 0:
		game_over = true
		_log("Ha vinto l'IA.")

func _log(text: String) -> void:
	log_lines.append(text)
	if log_label != null:
		log_label.modulate = Color(1.25, 1.18, 0.95)
		var tw := create_tween()
		tw.tween_property(log_label, "modulate", Color.WHITE, 0.45)
	if log_lines.size() > 22:
		log_lines.pop_front()

func _cost_pips(card: Dictionary) -> String:
	var pips := ""
	for i in int(card.get("elem_cost", 0)):
		pips += "●"
	for i in int(card.get("cost", 0)) - int(card.get("elem_cost", 0)):
		pips += "○"
	return pips if pips != "" else "—"

func _slug(name: String) -> String:
	var out := ""
	for ch in name.to_lower():
		if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9"):
			out += ch
		elif out != "" and not out.ends_with("_"):
			out += "_"
	return out.trim_suffix("_")

func _card_face(card: Dictionary) -> Texture2D:
	var key := _slug(card["name"])
	if not card_textures.has(key):
		var path := "res://assets/cards/" + key + ".jpg"
		card_textures[key] = load(path) if ResourceLoader.exists(path) else card_textures[card["type"]]
	return card_textures[key]

func _card_overlay_text(card: Dictionary) -> String:
	var symbol: String = ELEMENT_SYMBOL.get(card.get("element", ""), "")
	match card["type"]:
		"terrain":
			return "%s %s\n\n\n\n\n◆ %d  ▦ %d" % [card["name"].to_upper(), symbol, card["prod"], card["slots"]]
		"creature":
			return "%s %s\n%s\n\n\n\n[%d] [%d]" % [card["name"].to_upper(), symbol, _cost_pips(card), card["atk"], card["hp"]]
		_:
			return "%s %s\n%s" % [card["name"].to_upper(), symbol, _cost_pips(card)]

func _card_text(card: Dictionary) -> String:
	match card["type"]:
		"terrain":
			var symbol := "⛰"
			if card["tier"] == "ricco": symbol = "◆"
			if card["tier"] == "maledetto": symbol = "☠"
			return "%s %s\n\n%s\n\n◆ %d   ▦ %d" % [symbol, ELEMENT_SYMBOL[card["element"]], card["name"], card["prod"], card["slots"]]
		"structure":
			return "⌂ %s\n\n%s\n\n%s   ♟ %d" % [ELEMENT_SYMBOL[card["element"]], card["name"], _cost_pips(card), card["capacity"]]
		"creature":
			var extra := ""
			if int(card["upkeep"]) > 0:
				extra = "   ↻◆%d" % card["upkeep"]
			return "♞ %s\n\n%s\n\n%s\n⚔ %d   ♥ %d%s" % [ELEMENT_SYMBOL[card["element"]], card["name"], _cost_pips(card), card["atk"], card["hp"], extra]
		"quick":
			return "⚡ %s\n\n%s\n\n%s" % [ELEMENT_SYMBOL[card["element"]], card["name"], _cost_pips(card)]
		"trap":
			return "◈ %s\n\n%s\n\n%s" % [ELEMENT_SYMBOL[card["element"]], card["name"], _cost_pips(card)]
	return card["name"]

func _refresh() -> void:
	for child in enemy_row.get_children():
		child.queue_free()
	for child in player_row.get_children():
		child.queue_free()
	lane_controls.clear()
	for child in hand_box.get_children():
		child.queue_free()
	var p: Dictionary = players[0]
	var e: Dictionary = players[1]
	enemy_life_label.text = "♥ %d" % e["life"]
	player_life_label.text = "♥ %d" % p["life"]
	turn_label.text = "TURNO DI: TU" if current == 0 else "TURNO DI: IA"
	var mana_parts: Array[String] = []
	for el in ELEMENTS:
		if int(p["mana"][el]) > 0:
			mana_parts.append("%s %d" % [ELEMENT_SYMBOL[el], p["mana"][el]])
	mana_label.text = "MANA\n" + ("  ".join(mana_parts) if not mana_parts.is_empty() else "—")
	deck_label.text = "🂠\n\nMAZZO\n%d" % p["deck"].size()
	status_label.text = "Turno %d" % turn_number
	if game_over:
		status_label.text += " — PARTITA FINITA"
	if selected_hand >= 0:
		instruction_label.text = "Trascina la carta su un campo, o clicca il campo."
	elif not selected_creature.is_empty():
		instruction_label.text = "Scegli un bersaglio."
	else:
		instruction_label.text = "Passa sopra una carta per vederla, trascinala per usarla."
	for lane in LANES:
		var ep := _lane_panel(1, lane)
		enemy_row.add_child(ep)
		var pp := _lane_panel(0, lane)
		player_row.add_child(pp)

	for idx in p["hand"].size():
		var card: Dictionary = p["hand"][idx]
		var b := Button.new()
		b.text = ""
		b.flat = true
		var face := TextureRect.new()
		face.texture = _card_face(card)
		face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		face.set_anchors_preset(Control.PRESET_FULL_RECT)
		face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		face.custom_minimum_size = Vector2.ZERO
		b.add_child(face)
		b.add_theme_color_override("font_shadow_color", Color.BLACK)
		b.add_theme_constant_override("shadow_offset_x", 2)
		b.add_theme_constant_override("shadow_offset_y", 2)
		b.custom_minimum_size = Vector2(150, 212)
		b.add_theme_font_size_override("font_size", 20)
		var colors := _type_colors(card["type"])
		_paint_button(b, colors[0], colors[1])
		if not _can_pay(p, card):
			b.modulate = Color(0.55, 0.55, 0.55)
			b.tooltip_text = "Mana insufficiente o elemento sbagliato"
		if idx == selected_hand:
			b.text = "▶ " + b.text
			_paint_button(b, colors[0].lightened(0.25), Color(1.0, 0.9, 0.35))
		b.pivot_offset = Vector2(75, 212)
		var center := float(p["hand"].size() - 1) / 2.0
		b.rotation_degrees = (float(idx) - center) * 4.0
		b.mouse_entered.connect(_on_card_hover.bind(b, true))
		b.mouse_exited.connect(_on_card_hover.bind(b, false))
		b.gui_input.connect(_on_card_gui_input.bind(idx, b))
		b.pressed.connect(_on_hand_pressed.bind(idx))
		hand_box.add_child(b)

	log_label.text = "\n".join(log_lines)
	call_deferred("_layout_hand")

func _layout_hand() -> void:
	if hand_box == null:
		return
	var cards := hand_box.get_children()
	var count := cards.size()
	if count == 0:
		return
	var card_w := 150.0
	var spacing: float = min(118.0, max(62.0, (hand_box.size.x - card_w) / max(1.0, float(count - 1)))) if count > 1 else 0.0
	var total_w: float = card_w + spacing * float(count - 1)
	var start_x: float = (hand_box.size.x - total_w) / 2.0
	var center := float(count - 1) / 2.0
	for i in count:
		var b: Button = cards[i]
		var offset := float(i) - center
		var pos := Vector2(start_x + spacing * float(i), 28.0 + abs(offset) * 13.0)
		var rot := offset * 5.0
		b.size = Vector2(card_w, 212)
		b.position = pos
		b.rotation_degrees = rot
		b.pivot_offset = Vector2(card_w / 2.0, 212)
		b.set_meta("base_pos", pos)
		b.set_meta("base_rot", rot)
		b.z_index = i

func _lane_panel(owner: int, lane: int) -> PanelContainer:
	var p: Dictionary = players[owner]
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lane_controls[str(owner) + ":" + str(lane)] = panel
	if owner == 0:
		panel.add_theme_stylebox_override("panel", _style(Color(0.08, 0.13, 0.11), Color(0.45, 0.62, 0.42), 14, 2))
	else:
		panel.add_theme_stylebox_override("panel", _style(Color(0.14, 0.09, 0.10), Color(0.72, 0.42, 0.40), 14, 2))
	var box := VBoxContainer.new()
	panel.add_child(box)
	var t = p["terrains"][lane]
	var header := Button.new()
	header.flat = true
	var terrain_face := TextureRect.new()
	terrain_face.texture = _card_face(t) if t != null else card_textures["terrain"]
	terrain_face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	terrain_face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	terrain_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	terrain_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	terrain_face.custom_minimum_size = Vector2.ZERO
	header.add_child(terrain_face)
	header.add_theme_color_override("font_shadow_color", Color.BLACK)
	header.add_theme_constant_override("shadow_offset_x", 2)
	header.add_theme_constant_override("shadow_offset_y", 2)
	header.custom_minimum_size = Vector2(0, 120)
	header.size_flags_vertical = Control.SIZE_EXPAND_FILL
	header.add_theme_font_size_override("font_size", 26)
	if t == null:
		header.text = "·\n\n—"
	else:
		var symbol := "⛰"
		if t["tier"] == "ricco": symbol = "◆"
		if t["tier"] == "maledetto": symbol = "☠"
		var slots := ""
		for i in int(t["slots"]):
			slots += "⌂ " if i < t["structures"].size() else "▢ "
		var trap_text := "   ◈" if t.get("trap", null) != null else ""
		header.text = "◈" if t.get("trap", null) != null else ""
	if t == null:
		_paint_button(header, Color(0.13, 0.13, 0.15), Color(0.45, 0.45, 0.50))
	elif t["tier"] == "maledetto":
		_paint_button(header, Color(0.28, 0.08, 0.30), Color(0.85, 0.45, 1.0))
	elif t["tier"] == "ricco":
		_paint_button(header, Color(0.38, 0.30, 0.10), Color(1.0, 0.82, 0.35))
	else:
		_paint_button(header, Color(0.14, 0.30, 0.17), Color(0.50, 0.90, 0.50))
	header.pressed.connect(_on_lane_pressed.bind(owner, lane))
	box.add_child(header)
	if t != null:
		for s in t["structures"]:
			var sl := Label.new()
			sl.text = "⌂ %s  ♟%d" % [s["name"], s["capacity"]]
			box.add_child(sl)
	for c in p["creatures"][lane]:
		var b := Button.new()
		var state := ""
		if c["hidden"]:
			state += " [coperta]"
		if c["sick"]:
			state += " [summon sickness]"
		elif c["attacked"]:
			state += " [ha attaccato]"
		b.custom_minimum_size = Vector2(0, 40)
		b.add_theme_font_size_override("font_size", 19)
		b.text = "⚔ %d   ♥ %d   %s%s" % [c["atk"], c["hp"], c["name"], state]
		if c["hidden"]:
			_paint_button(b, Color(0.22, 0.18, 0.30), Color(0.65, 0.55, 0.95))
		elif owner == 0 and not c["sick"] and not c["attacked"]:
			_paint_button(b, Color(0.38, 0.18, 0.14), Color(1.0, 0.65, 0.40))
		else:
			_paint_button(b, Color(0.24, 0.20, 0.20), Color(0.65, 0.60, 0.58))
		b.pressed.connect(_on_creature_pressed.bind(owner, lane, c))
		box.add_child(b)
	if owner == 1 and not selected_creature.is_empty() and int(selected_creature["lane"]) == lane:
		if _uncovered_creatures(p, lane).is_empty():
			var direct := Button.new()
			direct.text = "⚔ ATTACCA IL GIOCATORE"
			_paint_button(direct, Color(0.55, 0.12, 0.10), Color(1.0, 0.45, 0.35))
			direct.pressed.connect(_on_direct_attack.bind(lane))
			box.add_child(direct)
	return panel

func _on_card_hover(b: Button, entered: bool) -> void:
	if drag_button == b:
		return
	var tween := create_tween()
	tween.set_parallel(true)
	if entered:
		b.z_index = 50
		tween.tween_property(b, "scale", Vector2(1.14, 1.14), 0.16)
		tween.tween_property(b, "rotation_degrees", 0.0, 0.16)
		if b.has_meta("base_pos"):
			tween.tween_property(b, "position", b.get_meta("base_pos") + Vector2(0, -48), 0.16)
	else:
		tween.tween_property(b, "scale", Vector2.ONE, 0.16)
		if b.has_meta("base_pos"):
			tween.tween_property(b, "position", b.get_meta("base_pos"), 0.16)
			tween.tween_property(b, "rotation_degrees", b.get_meta("base_rot"), 0.16)
		b.z_index = 0

func _on_card_gui_input(event: InputEvent, idx: int, b: Button) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			dragging_idx = idx
			drag_button = b
			drag_offset = b.get_global_mouse_position() - b.global_position
			b.z_index = 20
			b.top_level = true
			b.global_position = b.get_global_mouse_position() - drag_offset
		elif dragging_idx == idx:
			_finish_drag(idx, b)

func _input(event: InputEvent) -> void:
	if drag_button != null and event is InputEventMouseMotion:
		drag_button.global_position = get_global_mouse_position() - drag_offset
		var velocity_x: float = event.relative.x
		drag_button.rotation_degrees = clamp(velocity_x * 0.35, -14.0, 14.0)

func _finish_drag(idx: int, b: Button) -> void:
	var drop := get_global_mouse_position()
	var played := false
	var card: Dictionary = players[0]["hand"][idx] if idx < players[0]["hand"].size() else {}
	if not card.is_empty() and card["type"] == "quick":
		played = _play_hand_card(idx, 0)
	else:
		for lane in LANES:
			var panel: Control = lane_controls.get("0:" + str(lane), null)
			if panel != null and panel.get_global_rect().has_point(drop):
				played = _play_hand_card(idx, lane)
				break
	dragging_idx = -1
	drag_button = null
	if not played:
		_log("Carta non giocata: trascinala su uno dei tuoi campi.")
	_refresh()

func _on_hand_pressed(idx: int) -> void:
	if game_over or current != 0:
		return
	var card: Dictionary = players[0]["hand"][idx]
	if card["type"] == "quick":
		_play_hand_card(idx, 0)
	else:
		selected_hand = idx
		selected_creature = {}
		_log("Selezionata %s. Ora clicca un tuo lane." % card["name"])
	_refresh()

func _on_lane_pressed(owner: int, lane: int) -> void:
	if game_over or current != 0:
		return
	if owner == 0 and selected_hand >= 0:
		_play_hand_card(selected_hand, lane)
	_refresh()

func _on_creature_pressed(owner: int, lane: int, creature: Dictionary) -> void:
	if game_over or current != 0:
		return
	if owner == 0:
		selected_creature = {"lane": lane, "creature": creature}
		selected_hand = -1
		_log("Selezionata %s." % creature["name"])
	else:
		if selected_creature.is_empty():
			_log("Prima seleziona una tua creatura.")
		elif int(selected_creature["lane"]) != lane:
			_log("Puoi attaccare solo nel lane davanti alla tua creatura.")
		else:
			_attack(0, lane, selected_creature["creature"], creature)
			selected_creature = {}
	_refresh()

func _on_direct_attack(lane: int) -> void:
	if selected_creature.is_empty():
		return
	_attack(0, lane, selected_creature["creature"], {})
	selected_creature = {}
	_refresh()
