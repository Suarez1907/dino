extends Node

const CATALOG_PATH := "res://data/animals.json"
const MODEL_PATH := "res://assets/models/zoo/"
const SAVE_PATH := "user://zoo_save.cfg"
const ZONES := [
	{"id":"savannah", "name":"Savana", "icon":"🌾", "sky":"#d2e9d8", "ground":"#93bd79"},
	{"id":"jungle", "name":"Yağmur Ormanı", "icon":"🌿", "sky":"#c8e3ce", "ground":"#70a66d"},
	{"id":"polar", "name":"Kutup", "icon":"❄️", "sky":"#cfe6ec", "ground":"#d7ecee"},
	{"id":"wetlands", "name":"Sulak Alan", "icon":"🪷", "sky":"#c5e2dc", "ground":"#83b28b"},
	{"id":"forest", "name":"Orman", "icon":"🍃", "sky":"#cee0c5", "ground":"#83a96e"},
	{"id":"farm", "name":"Çiftlik", "icon":"🌻", "sky":"#dce9cf", "ground":"#a9c67e"},
]
const FOODS := {
	"leaf":{"name":"Yaprak", "icon":"🥬", "color":"#80bd65"},
	"fruit":{"name":"Meyve", "icon":"🍎", "color":"#f3a06a"},
	"fish":{"name":"Balık", "icon":"🐟", "color":"#91c9dc"},
	"carrot":{"name":"Havuç", "icon":"🥕", "color":"#f5b15b"},
	"hay":{"name":"Saman", "icon":"🌾", "color":"#e8cd71"},
	"bamboo":{"name":"Bambu", "icon":"🎋", "color":"#99c875"},
	"meat":{"name":"Özel yem", "icon":"🍗", "color":"#e69c91"},
}

var animals: Array = []
var save_data := {"fed": {}, "points": 0, "visits": 0}
var active_zone := "savannah"
var selected_animal: Dictionary = {}
var selected_food := ""
var feedback_text := "Önce bir dost seç, sonra ona uygun yemi bul!"
var feedback_good := false
var modal_open := false
var world_root: Node3D
var ui_root: Control
var ui_layer: CanvasLayer
var environment: Environment
var ground_material: StandardMaterial3D
var habitat_decor: Node3D
var animal_holder: Node3D
var child_holder: Node3D
var animal_model: Node3D
var child_model: Node3D
var animal_base_y := 0.0
var clock := 0.0
var feed_timer := 0.0
var selected_zone_node: Dictionary = {}

func _ready() -> void:
	_display_setup()
	_load_catalog()
	_load_save()
	_make_world()
	_make_interface()
	var first: Dictionary = _animal_by_id("giraffe")
	if first.is_empty() and not animals.is_empty(): first = animals[0]
	if not first.is_empty(): _select_animal(str(first.get("id", "")))
	set_process(true)

func _display_setup() -> void:
	get_window().title = "Minik Hayvanat Bahçesi — Bakıcı Yardımcısı"
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND

func _load_catalog() -> void:
	if not FileAccess.file_exists(CATALOG_PATH):
		push_error("Hayvan kataloğu bulunamadı: " + CATALOG_PATH)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CATALOG_PATH))
	if parsed is Array:
		animals = parsed
	else:
		push_error("Hayvan kataloğu okunamadı.")

func _load_save() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) == OK:
		save_data.fed = cfg.get_value("progress", "fed", {})
		save_data.points = int(cfg.get_value("progress", "points", 0))
		save_data.visits = int(cfg.get_value("progress", "visits", 0))

func _save_progress() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("progress", "fed", save_data.fed)
	cfg.set_value("progress", "points", save_data.points)
	cfg.set_value("progress", "visits", save_data.visits)
	cfg.save(SAVE_PATH)

func _make_world() -> void:
	world_root = Node3D.new()
	world_root.name = "ZooPark"
	add_child(world_root)
	var world_environment := WorldEnvironment.new()
	environment = Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("#d2e9d8")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#dcebd6")
	environment.ambient_light_energy = 0.8
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	world_environment.environment = environment
	world_root.add_child(world_environment)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -28, 0)
	sun.light_color = Color("#fff0d3")
	sun.light_energy = 1.2
	sun.shadow_enabled = true
	world_root.add_child(sun)
	var fill := OmniLight3D.new()
	fill.position = Vector3(4, 4, 3)
	fill.light_color = Color("#d7edff")
	fill.light_energy = 0.55
	fill.omni_range = 18
	world_root.add_child(fill)
	var camera := Camera3D.new()
	camera.position = Vector3(7.1, 5.0, 9.8)
	camera.fov = 42.0
	world_root.add_child(camera)
	camera.look_at(Vector3(0, 1.0, 0), Vector3.UP)
	var ground := MeshInstance3D.new()
	var ground_mesh := PlaneMesh.new()
	ground_mesh.size = Vector2(100, 100)
	ground.mesh = ground_mesh
	ground.position.y = -0.14
	ground_material = StandardMaterial3D.new()
	ground_material.albedo_color = Color("#93bd79")
	ground_material.roughness = 0.92
	ground.material_override = ground_material
	world_root.add_child(ground)
	_add_box(world_root, Vector3(8.0, 0.10, 7.6), Vector3(0, -0.06, 0), Color("#e4d7bc"))
	_add_box(world_root, Vector3(7.3, 0.04, 6.9), Vector3(0, 0.015, 0), Color("#cbb88f"))
	_build_fence()
	_build_trees()
	habitat_decor = Node3D.new()
	habitat_decor.name = "HabitatDecor"
	world_root.add_child(habitat_decor)
	animal_holder = Node3D.new()
	animal_holder.name = "AnimalSpot"
	animal_holder.position = Vector3(1.55, 0.0, -0.15)
	world_root.add_child(animal_holder)
	child_holder = Node3D.new()
	child_holder.name = "ChildSpot"
	child_holder.position = Vector3(-2.2, 0.0, 2.1)
	world_root.add_child(child_holder)
	child_model = _spawn_model("child", child_holder, 1.66)
	var dish := MeshInstance3D.new()
	var dish_mesh := CylinderMesh.new()
	dish_mesh.top_radius = 0.43
	dish_mesh.bottom_radius = 0.34
	dish_mesh.height = 0.14
	dish_mesh.radial_segments = 24
	dish.mesh = dish_mesh
	dish.position = Vector3(0.88, 0.13, 2.5)
	var dish_material := StandardMaterial3D.new()
	dish_material.albedo_color = Color("#fff7e8")
	dish_material.roughness = 0.38
	dish.material_override = dish_material
	world_root.add_child(dish)
	_apply_zone("savannah")

func _build_fence() -> void:
	var wood := Color("#9b714e")
	for z in [-3.15, -2.15]:
		for i in range(11):
			var x := -4.45 + float(i) * 0.89
			_add_cylinder(world_root, 0.07, 0.86, Vector3(x, 0.43, z), wood)
		for y in [0.37, 0.68]:
			_add_box(world_root, Vector3(8.9, 0.10, 0.12), Vector3(0, y, z), wood)
	for x in [-4.45, 4.45]:
		for z in [-2.85, -1.90, -0.95]:
			_add_cylinder(world_root, 0.07, 0.86, Vector3(x, 0.43, z), wood)
		for y in [0.37, 0.68]:
			_add_box(world_root, Vector3(0.12, 0.10, 2.85), Vector3(x, y, -1.9), wood)

func _build_trees() -> void:
	for pos in [Vector3(-6.8,0,-5.6),Vector3(-5.8,0,-7.2),Vector3(6.6,0,-5.8),Vector3(7.1,0,-3.5),Vector3(-7.3,0,0.4),Vector3(7.6,0,0.8),Vector3(-6.6,0,5.7),Vector3(6.2,0,6.1)]:
		_add_cylinder(world_root, 0.20, 1.2, pos + Vector3(0,0.6,0), Color("#8b5d3b"))
		_add_sphere(world_root, 0.92, pos + Vector3(0,1.55,0), Color("#62a167"))
		_add_sphere(world_root, 0.64, pos + Vector3(0.38,1.97,0.10), Color("#77ae6b"))
	for i in range(30):
		var angle := float(i) * 2.399
		var radius := 4.9 + float(i % 4) * 0.24
		_add_sphere(world_root, 0.10, Vector3(cos(angle)*radius,0.33,sin(angle)*radius), Color("#efbb65") if i % 2 == 0 else Color("#df8fa0"))

func _apply_zone(zone_id: String) -> void:
	active_zone = zone_id
	var data := _zone_data(zone_id)
	var sky: Color = Color(str(data.get("sky", "#d2e9d8")))
	environment.background_color = sky
	ground_material.albedo_color = Color(str(data.get("ground", "#93bd79")))
	if is_instance_valid(habitat_decor):
		habitat_decor.queue_free()
	habitat_decor = Node3D.new()
	habitat_decor.name = "HabitatDecor"
	world_root.add_child(habitat_decor)
	if zone_id == "savannah":
		_add_cylinder(habitat_decor, 0.16, 1.4, Vector3(-5.0,0.7,-1.9), Color("#4d9467"))
		_add_cylinder(habitat_decor, 0.16, 1.1, Vector3(5.0,0.55,-1.7), Color("#4d9467"))
	elif zone_id == "polar":
		_add_sphere(habitat_decor, 1.3, Vector3(-5.1,0.5,-1.2), Color("#d7e7e8"))
		_add_sphere(habitat_decor, 1.1, Vector3(5.2,0.4,0.3), Color("#c7dce0"))
		_add_box(habitat_decor, Vector3(5,0.04,2.8), Vector3(0,-0.045,-2.5), Color("#a7d3df"))
	elif zone_id == "wetlands":
		_add_box(habitat_decor, Vector3(5.8,0.04,3.4), Vector3(0,-0.045,-2.3), Color("#6bbac0"))
		for i in range(15):
			var x := -3.2 + float(i) * 0.45
			_add_cylinder(habitat_decor, 0.03, 0.85, Vector3(x,0.42,-3.7 + float(i%3)*0.25), Color("#718f56"))
	elif zone_id == "jungle" or zone_id == "forest":
		for p in [Vector3(-5,0,-1),Vector3(5,0,-1),Vector3(-5.2,0,1.7),Vector3(5.2,0,1.8)]:
			_add_sphere(habitat_decor, 1.15, p + Vector3(0,1.3,0), Color("#4b965e") if zone_id == "jungle" else Color("#668e5e"))
	elif zone_id == "farm":
		_add_box(habitat_decor, Vector3(2.1,1.5,1.3), Vector3(-6.0,0.75,-3.8), Color("#db7d62"))
		_add_box(habitat_decor, Vector3(2.6,0.18,1.7), Vector3(-6.0,1.58,-3.8), Color("#805646"))

func _make_interface() -> void:
	ui_layer = CanvasLayer.new()
	ui_layer.layer = 20
	add_child(ui_layer)
	ui_root = Control.new()
	ui_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui_root.mouse_filter = Control.MOUSE_FILTER_PASS
	ui_layer.add_child(ui_root)
	_build_header()
	_build_habitat_panel()
	_build_care_panel()
	_build_bottom_hint()

func _build_header() -> void:
	var mobile: bool = get_viewport().get_visible_rect().size.x < 1000.0
	var panel := _panel_at(ui_root, Color("#f8fcf2"), 20, 18, -20, 88, "wide")
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6 if mobile else 14)
	panel.add_child(row)
	if not mobile:
		var paw := _label("🐾", 30, Color("#477b59"))
		row.add_child(paw)
	var brand := VBoxContainer.new()
	brand.add_theme_constant_override("separation", 0)
	brand.add_child(_label("Minik Hayvanat Bahçesi", 14 if mobile else 24, Color("#293a32")))
	if not mobile: brand.add_child(_label("BİRLİKTE BAK, BİRLİKTE ÖĞREN", 10, Color("#77867a")))
	row.add_child(brand)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(spacer)
	if mobile:
		row.add_child(_label("★ %d/30" % _fed_count(), 12, Color("#906a22")))
	else:
		row.add_child(_label("★  %d / 30 bakım yıldızı" % _fed_count(), 17, Color("#906a22")))
		row.add_child(_label("✦  %d iyilik puanı" % int(save_data.points), 15, Color("#477b59")))
	var journal := _button("Defter" if mobile else "📖  Bakıcı defterim", Color("#477b59"), Color.WHITE, 58 if mobile else 175, 40 if mobile else 46)
	journal.pressed.connect(_show_journal)
	row.add_child(journal)

func _build_habitat_panel() -> void:
	var mobile: bool = get_viewport().get_visible_rect().size.x < 1000.0
	var panel := _panel_at(ui_root, Color("#fffdf7"), 12, 96, -12, 270, "mobile-top") if mobile else _panel_at(ui_root, Color("#fffdf7"), 20, 106, 326, -18, "left")
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 5 if mobile else 8)
	panel.add_child(box)
	if mobile:
		var heading := HBoxContainer.new()
		heading.add_child(_label("Hayvan alanları", 17, Color("#293a32")))
		var heading_spacer := Control.new()
		heading_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		heading.add_child(heading_spacer)
		heading.add_child(_label("%s  %d dost" % [str(_zone_data(active_zone).icon), _animals_in_zone(active_zone).size()], 11, Color("#718078")))
		box.add_child(heading)
		var zone_scroll := ScrollContainer.new()
		zone_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
		zone_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		zone_scroll.custom_minimum_size = Vector2(0, 42)
		box.add_child(zone_scroll)
		var zone_row := HBoxContainer.new()
		zone_row.add_theme_constant_override("separation", 5)
		zone_scroll.add_child(zone_row)
		for zone in ZONES:
			var z_id: String = str(zone.id)
			var button := _button("%s  %s" % [str(zone.icon), str(zone.name)], Color("#e7f0e4") if z_id == active_zone else Color("#f5f5ee"), Color("#405a48"), 132, 38)
			button.pressed.connect(_select_zone.bind(z_id))
			zone_row.add_child(button)
		var animal_scroll := ScrollContainer.new()
		animal_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
		animal_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		animal_scroll.custom_minimum_size = Vector2(0, 42)
		box.add_child(animal_scroll)
		var animal_row := HBoxContainer.new()
		animal_row.add_theme_constant_override("separation", 5)
		animal_scroll.add_child(animal_row)
		for animal in _animals_in_zone(active_zone):
			var id: String = str(animal.id)
			var star := " ★" if save_data.fed.has(id) else ""
			var button := _button("%s %s%s" % [str(animal.emoji), str(animal.name), star], Color("#e8f0e4") if id == str(selected_animal.get("id", "")) else Color("#fffefa"), Color("#35483c"), 118, 38)
			button.pressed.connect(_select_animal.bind(id))
			animal_row.add_child(button)
		return
	box.add_child(_label("KEŞFET", 10, Color("#849188")))
	box.add_child(_label("Hayvan alanları", 22, Color("#293a32")))
	box.add_child(_label("Bir bölge seç, dostlarınla tanış.", 12, Color("#78857d")))
	var zone_list := VBoxContainer.new()
	zone_list.add_theme_constant_override("separation", 4)
	box.add_child(zone_list)
	for zone in ZONES:
		var z_id: String = str(zone.id)
		var count := _animals_in_zone(z_id).size()
		var done := _zone_fed_count(z_id)
		var button := _button("%s  %s       %d/%d" % [str(zone.icon), str(zone.name), done, count], Color("#e7f0e4") if z_id == active_zone else Color("#f5f5ee"), Color("#405a48"), 0, 43)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.pressed.connect(_select_zone.bind(z_id))
		zone_list.add_child(button)
	box.add_child(_label("BU ALANDA   ·   %d DOST" % _animals_in_zone(active_zone).size(), 10, Color("#849188")))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(scroll)
	var animal_list := VBoxContainer.new()
	animal_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	animal_list.add_theme_constant_override("separation", 4)
	scroll.add_child(animal_list)
	for animal in _animals_in_zone(active_zone):
		var id: String = str(animal.id)
		var star := " ★" if save_data.fed.has(id) else "   ›"
		var button := _button("%s   %s%s" % [str(animal.emoji), str(animal.name), star], Color("#e8f0e4") if id == str(selected_animal.get("id", "")) else Color("#fffefa"), Color("#35483c"), 0, 43)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.pressed.connect(_select_animal.bind(id))
		animal_list.add_child(button)
	box.add_child(HSeparator.new())
	box.add_child(_label("●  Bakıcı yardımcısı göreve hazır", 10, Color("#718778")))

func _build_care_panel() -> void:
	var mobile: bool = get_viewport().get_visible_rect().size.x < 1000.0
	var panel := _panel_at(ui_root, Color("#fffdf7"), 12, -420, -12, -12, "mobile-bottom") if mobile else _panel_at(ui_root, Color("#fffdf7"), -350, 106, -20, -18, "right")
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 5 if mobile else 9)
	panel.add_child(box)
	box.add_child(_label("●  ZİYARET ZAMANI", 10, Color("#52775c")))
	box.add_child(_label("%s  %s" % [str(selected_animal.get("emoji", "🐾")), str(selected_animal.get("name", "Hayvan dostun"))], 27, Color("#293a32")))
	box.add_child(_label("%s beslenir" % str(selected_animal.get("diet", "")), 12, Color("#708074")))
	var fact := _label(str(selected_animal.get("fact", "")), 13, Color("#69776e"))
	fact.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(fact)
	box.add_child(HSeparator.new())
	box.add_child(_label("KÜÇÜK BİR İKRAM", 10, Color("#849188")))
	box.add_child(_label("Ne yemeyi sever?", 18, Color("#293a32")))
	var food_row := HBoxContainer.new()
	food_row.add_theme_constant_override("separation", 6)
	box.add_child(food_row)
	for food_id in _food_options():
		var food: Dictionary = FOODS.get(food_id, FOODS.fruit)
		var button := _button("%s\n%s" % [str(food.icon), str(food.name)], Color(str(food.color)) if selected_food == food_id else Color("#f5f4ed"), Color("#405348"), 84 if not mobile else 72, 72 if not mobile else 62)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.pressed.connect(_select_food.bind(food_id))
		food_row.add_child(button)
	var message := _label(("✨  " if feedback_good else "🌱  ") + feedback_text, 11, Color("#4e7655") if feedback_good else Color("#718078"))
	message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(message)
	var feed_button := _button("Yemeği ikram et  →" if selected_food != "" else "Önce bir yem seç", Color("#e97659") if selected_food != "" else Color("#d9ddd5"), Color.WHITE if selected_food != "" else Color("#859087"), 0, 50)
	feed_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	feed_button.disabled = selected_food == ""
	feed_button.pressed.connect(_feed)
	box.add_child(feed_button)
	var record_text := "Bu dostu %d kez besledin  ★" % int(save_data.fed.get(str(selected_animal.get("id", "")),0)) if save_data.fed.has(str(selected_animal.get("id", ""))) else "İlk ikramını bekliyor  ♡"
	if mobile: record_text += "  ·  ✦ %d puan" % int(save_data.points)
	box.add_child(_label(record_text, 10, Color("#8a998d")))

func _build_bottom_hint() -> void:
	if get_viewport().get_visible_rect().size.x < 1000.0: return
	var hint := _panel_at(ui_root, Color("#f8fcf0"), -420, -72, 420, -16, "bottom-center")
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	hint.add_child(row)
	row.add_child(_label("🧢", 19, Color("#a77937")))
	var text := _label("Bakıcı kuralı: Dostlarımıza yalnızca onların özel yemini ikram ediyoruz.", 11, Color("#68786c"))
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	row.add_child(text)

func _select_zone(zone_id: String) -> void:
	active_zone = zone_id
	_apply_zone(zone_id)
	var items := _animals_in_zone(zone_id)
	if not items.is_empty(): _select_animal(str(items[0].id))

func _select_animal(id: String) -> void:
	var animal := _animal_by_id(id)
	if animal.is_empty(): return
	selected_animal = animal
	active_zone = str(animal.zone)
	selected_food = ""
	feedback_good = false
	feedback_text = "Bu dost için doğru ikramı seç; sana güveniyor!"
	_apply_zone(active_zone)
	if is_instance_valid(animal_model): animal_model.queue_free()
	animal_model = _spawn_model(id, animal_holder, 2.42)
	_refresh_ui()

func _select_food(food_id: String) -> void:
	selected_food = food_id
	feedback_good = food_id == str(selected_animal.get("food", ""))
	feedback_text = "Evet! %s bu yemi çok sever." % str(selected_animal.get("name", "Dostun")) if feedback_good else "%s seçtin. İstersen şimdi deneyebilirsin." % str(FOODS[food_id].name)
	_refresh_ui()

func _feed() -> void:
	if selected_food == "": return
	var correct := str(selected_animal.get("food", ""))
	if selected_food != correct:
		feedback_good = false
		feedback_text = "Güzel deneme! %s için %s daha uygun." % [str(selected_animal.get("name", "Dostun")), str(FOODS[correct].name).to_lower()]
		selected_food = ""
		_refresh_ui()
		return
	var id := str(selected_animal.get("id", ""))
	var first_time: bool = not save_data.fed.has(id)
	save_data.fed[id] = int(save_data.fed.get(id, 0)) + 1
	save_data.points = int(save_data.points) + (10 if first_time else 3)
	save_data.visits = int(save_data.visits) + 1
	selected_food = ""
	feedback_good = true
	feedback_text = "%s ile tanıştın; bakım yıldızın senin!" % str(selected_animal.get("name", "Dostun")) if first_time else "%s ikramını afiyetle yedi!" % str(selected_animal.get("name", "Dostun"))
	feed_timer = 2.2
	_save_progress()
	_refresh_ui()

func _process(delta: float) -> void:
	clock += delta
	if feed_timer > 0.0: feed_timer = maxf(0.0, feed_timer - delta)
	if is_instance_valid(animal_model):
		var bounce := absf(sin(clock * 10.0)) * 0.10 if feed_timer > 0.0 else sin(clock * 1.8) * 0.025
		animal_model.position.y = animal_base_y + bounce
		animal_model.rotation.y = sin(clock * 0.36) * 0.08 + (sin(clock * 8.0) * 0.08 if feed_timer > 0.0 else 0.0)
	if is_instance_valid(child_model): child_model.rotation.y = sin(clock * 0.8) * 0.12

func _show_journal() -> void:
	if modal_open: return
	modal_open = true
	var shade := ColorRect.new()
	shade.name = "JournalShade"
	shade.color = Color(0.12,0.18,0.14,0.52)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_STOP
	ui_root.add_child(shade)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.add_child(center)
	var card := _panel(center, Color("#fffdf7"))
	var view_size := get_viewport().get_visible_rect().size
	card.custom_minimum_size = Vector2(maxf(280.0, minf(900.0, view_size.x - 32.0)), maxf(420.0, minf(700.0, view_size.y - 32.0)))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	card.add_child(box)
	var header := HBoxContainer.new()
	header.add_child(_label("📖  Bakıcı defterim", 28, Color("#293a32")))
	var spacer := Control.new(); spacer.size_flags_horizontal=Control.SIZE_EXPAND_FILL; header.add_child(spacer)
	var close := _button("Kapat  ×", Color("#e7f0e4"), Color("#405a48"), 100, 40)
	close.pressed.connect(func(): shade.queue_free(); modal_open=false)
	header.add_child(close); box.add_child(header)
	box.add_child(_label("%d / 30 dostla tanıştın" % _fed_count(), 13, Color("#748278")))
	var scroll := ScrollContainer.new(); scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL; box.add_child(scroll)
	var content := VBoxContainer.new(); content.size_flags_horizontal=Control.SIZE_EXPAND_FILL; content.add_theme_constant_override("separation",12); scroll.add_child(content)
	for zone in ZONES:
		content.add_child(_label("%s  %s" % [str(zone.icon),str(zone.name)],16,Color("#526b58")))
		var grid := GridContainer.new(); grid.columns=3 if view_size.x < 800.0 else 5; grid.add_theme_constant_override("h_separation",6); grid.add_theme_constant_override("v_separation",6); content.add_child(grid)
		for animal in _animals_in_zone(str(zone.id)):
			var animal_id := str(animal.id)
			var done: bool = save_data.fed.has(animal_id)
			var button := _button("%s\n%s%s" % [str(animal.emoji),str(animal.name),"  ★" if done else ""], Color("#edf4e9") if done else Color("#f5f4ed"), Color("#405348"), 88 if view_size.x < 800.0 else 150, 65)
			button.pressed.connect(func(): shade.queue_free(); modal_open=false; _select_animal(animal_id))
			grid.add_child(button)

func _refresh_ui() -> void:
	if not is_instance_valid(ui_layer): return
	ui_layer.queue_free()
	ui_layer = null
	_make_interface()

func _food_options() -> Array:
	var correct := str(selected_animal.get("food", "fruit"))
	var result: Array = [correct]
	for id in FOODS.keys():
		if id != correct and result.size() < 3: result.append(id)
	return result

func _animals_in_zone(zone_id: String) -> Array:
	var result: Array = []
	for animal in animals:
		if str(animal.get("zone", "")) == zone_id: result.append(animal)
	return result

func _animal_by_id(id: String) -> Dictionary:
	for animal in animals:
		if str(animal.get("id", "")) == id: return animal
	return {}

func _zone_data(zone_id: String) -> Dictionary:
	for zone in ZONES:
		if str(zone.id) == zone_id: return zone
	return ZONES[0]

func _fed_count() -> int:
	var total := 0
	for animal in animals:
		if save_data.fed.has(str(animal.get("id", ""))): total += 1
	return total

func _zone_fed_count(zone_id: String) -> int:
	var total := 0
	for animal in _animals_in_zone(zone_id):
		if save_data.fed.has(str(animal.get("id", ""))): total += 1
	return total

func _spawn_model(id: String, parent: Node3D, target_height: float) -> Node3D:
	var scene: PackedScene = load(MODEL_PATH + id + ".glb") as PackedScene
	if scene == null:
		push_warning("Model yüklenemedi: " + id)
		var fallback := Node3D.new()
		var ball := MeshInstance3D.new(); var sphere := SphereMesh.new(); sphere.radius=0.65; sphere.height=1.3; ball.mesh=sphere
		var fallback_mat := StandardMaterial3D.new(); fallback_mat.albedo_color=Color("#db9c61"); ball.material_override=fallback_mat; fallback.add_child(ball); parent.add_child(fallback); return fallback
	var instance := scene.instantiate() as Node3D
	if instance == null: return Node3D.new()
	var bounds := _measure_bounds(instance)
	var height := maxf(bounds[1].y - bounds[0].y, 0.1)
	var scale := target_height / height
	instance.scale = Vector3.ONE * scale
	parent.add_child(instance)
	instance.position.y = -bounds[0].y * scale
	if parent == animal_holder: animal_base_y = instance.position.y
	return instance

func _measure_bounds(node: Node, parent_transform: Transform3D = Transform3D.IDENTITY, bounds: Array = []) -> Array:
	if bounds.is_empty(): bounds = [Vector3(INF,INF,INF), Vector3(-INF,-INF,-INF)]
	var local := Transform3D.IDENTITY
	if node is Node3D: local = (node as Node3D).transform
	var current := parent_transform * local
	if node is VisualInstance3D:
		var aabb: AABB = (node as VisualInstance3D).get_aabb()
		for x in [aabb.position.x, aabb.end.x]:
			for y in [aabb.position.y, aabb.end.y]:
				for z in [aabb.position.z, aabb.end.z]:
					var point := current * Vector3(x,y,z)
					bounds[0] = bounds[0].min(point)
					bounds[1] = bounds[1].max(point)
	for child in node.get_children(): _measure_bounds(child, current, bounds)
	return bounds

func _panel_at(parent: Control, color: Color, left: float, top: float, right: float, bottom: float, mode: String) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	match mode:
		"wide":
			panel.anchor_left=0.0; panel.anchor_right=1.0; panel.anchor_top=0.0; panel.anchor_bottom=0.0
		"right":
			panel.anchor_left=1.0; panel.anchor_right=1.0; panel.anchor_top=0.0; panel.anchor_bottom=1.0
		"mobile-top":
			panel.anchor_left=0.0; panel.anchor_right=1.0; panel.anchor_top=0.0; panel.anchor_bottom=0.0
		"mobile-bottom":
			panel.anchor_left=0.0; panel.anchor_right=1.0; panel.anchor_top=1.0; panel.anchor_bottom=1.0
		"bottom-center":
			panel.anchor_left=0.5; panel.anchor_right=0.5; panel.anchor_top=1.0; panel.anchor_bottom=1.0
		_:
			panel.anchor_left=0.0; panel.anchor_right=0.0; panel.anchor_top=0.0; panel.anchor_bottom=1.0
	panel.offset_left=left; panel.offset_top=top; panel.offset_right=right; panel.offset_bottom=bottom
	panel.add_theme_stylebox_override("panel", _style(color))
	parent.add_child(panel)
	return panel

func _panel(parent: Control, color: Color) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _style(color))
	parent.add_child(panel)
	return panel

func _style(color: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color=color
	style.corner_radius_top_left=20; style.corner_radius_top_right=20; style.corner_radius_bottom_left=20; style.corner_radius_bottom_right=20
	style.content_margin_left=14; style.content_margin_right=14; style.content_margin_top=12; style.content_margin_bottom=12
	style.border_width_left=1; style.border_width_right=1; style.border_width_top=1; style.border_width_bottom=1
	style.border_color=Color(1,1,1,0.78)
	style.shadow_color=Color(0.18,0.25,0.19,0.12); style.shadow_size=10; style.shadow_offset=Vector2(0,4)
	return style

func _button(text: String, bg: Color, fg: Color, width: float, height: float) -> Button:
	var button := Button.new()
	button.text=text
	button.custom_minimum_size=Vector2(width,height)
	button.add_theme_font_size_override("font_size",14)
	button.add_theme_color_override("font_color",fg)
	button.add_theme_color_override("font_hover_color",fg)
	button.add_theme_color_override("font_pressed_color",fg)
	button.add_theme_stylebox_override("normal",_button_style(bg))
	button.add_theme_stylebox_override("hover",_button_style(bg.lightened(0.05)))
	button.add_theme_stylebox_override("pressed",_button_style(bg.darkened(0.04)))
	button.add_theme_stylebox_override("disabled",_button_style(Color("#d9ddd5")))
	return button

func _button_style(color: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color=color
	style.corner_radius_top_left=13; style.corner_radius_top_right=13; style.corner_radius_bottom_left=13; style.corner_radius_bottom_right=13
	style.content_margin_left=9; style.content_margin_right=9; style.content_margin_top=5; style.content_margin_bottom=5
	return style

func _label(text: String, size: int, color: Color) -> Label:
	var label := Label.new()
	label.text=text
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",color)
	return label

func _add_box(parent: Node3D, size: Vector3, pos: Vector3, color: Color) -> MeshInstance3D:
	var item := MeshInstance3D.new(); var shape := BoxMesh.new(); shape.size=size; item.mesh=shape; item.position=pos
	var material := StandardMaterial3D.new(); material.albedo_color=color; material.roughness=0.88; item.material_override=material; item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON; parent.add_child(item); return item

func _add_sphere(parent: Node3D, radius: float, pos: Vector3, color: Color) -> MeshInstance3D:
	var item := MeshInstance3D.new(); var shape := SphereMesh.new(); shape.radius=radius; shape.height=radius*2.0; shape.radial_segments=16; shape.rings=10; item.mesh=shape; item.position=pos
	var material := StandardMaterial3D.new(); material.albedo_color=color; item.material_override=material; item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON; parent.add_child(item); return item

func _add_cylinder(parent: Node3D, radius: float, height: float, pos: Vector3, color: Color) -> MeshInstance3D:
	var item := MeshInstance3D.new(); var shape := CylinderMesh.new(); shape.top_radius=radius; shape.bottom_radius=radius; shape.height=height; shape.radial_segments=8; item.mesh=shape; item.position=pos
	var material := StandardMaterial3D.new(); material.albedo_color=color; item.material_override=material; item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON; parent.add_child(item); return item
