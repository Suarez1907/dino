extends Node3D

## Açık dünya katmanı: gündüz/gece döngüsü, hava durumu, yaban hayatı ve
## uzak mesafe LOD yönetimi. DigWorld tarafından kurulur, kendi sürecini sürer.

const DAY_LENGTH := 600.0  ## saniyede tam bir gün (gerçekçi tempo)
const TERRAIN_SIZE := 320.0
const CLEAR_RADIUS := 18.0
const NATURE_SEED := 20260517
const NATURE_DIR := "res://assets/models/nature/"

var env: Environment
var sun: DirectionalLight3D
var fill: DirectionalLight3D
var time_of_day := 9.0  ## 0..24
var weather := "clear"
var weather_timer := 0.0
var wildlife: Array = []
var _wild_root: Node3D
var _rng := RandomNumberGenerator.new()
var _terrain: Node = null
var _nature_root: Node3D

func setup(environment: Environment, sun_light: DirectionalLight3D, fill_light: DirectionalLight3D, terrain: Node) -> void:
	env = environment
	sun = sun_light
	fill = fill_light
	_terrain = terrain
	_rng.seed = int(Time.get_unix_time_from_system())

func _ready() -> void:
	_wild_root = Node3D.new()
	_wild_root.name = "Wildlife"
	add_child(_wild_root)
	_spawn_herds()
	_scatter_nature()
	_apply_time_of_day()

func _process(delta: float) -> void:
	time_of_day = fmod(time_of_day + delta * (24.0 / DAY_LENGTH), 24.0)
	_apply_time_of_day()
	_tick_weather(delta)
	_tick_wildlife(delta)

func _apply_time_of_day() -> void:
	if env == null:
		return
	# Güneş açısı: gündüz yay, gece altında.
	var t := time_of_day
	var sun_angle := (t - 6.0) / 12.0 * PI
	var daylight: float = clampf(sin(sun_angle), 0.0, 1.0)
	var dusk: float = clampf(1.0 - absf(daylight - 0.25) * 4.0, 0.0, 1.0)
	if sun:
		sun.rotation_degrees = Vector3(-rad_to_deg(sun_angle) * 0.8 - 6.0, 35.0, 0.0)
		sun.light_energy = lerpf(0.06, 1.45, daylight)
		sun.light_color = Color(1.0, 0.95, 0.86).lerp(Color(1.0, 0.62, 0.36), dusk * 0.7)
		sun.shadow_enabled = daylight > 0.05
	if fill:
		fill.light_energy = lerpf(0.10, 0.30, daylight)
	env.ambient_light_energy = lerpf(0.22, 0.9, daylight)
	env.tonemap_exposure = lerpf(1.25, 1.02, daylight)
	env.adjustment_saturation = lerpf(0.82, 1.18, daylight)
	if env.background_mode == Environment.BG_SKY and env.sky and env.sky.sky_material is ProceduralSkyMaterial:
		var mat := env.sky.sky_material as ProceduralSkyMaterial
		mat.sky_top_color = mat.sky_top_color.lerp(Color(0.03, 0.05, 0.12), 0.0)
		mat.sky_energy_multiplier = lerpf(0.35, 1.0, daylight)

func _tick_weather(delta: float) -> void:
	weather_timer -= delta
	if weather_timer > 0.0:
		return
	weather_timer = _rng.randf_range(70.0, 160.0)
	var roll := _rng.randf()
	weather = "rain" if roll > 0.82 else ("overcast" if roll > 0.6 else "clear")
	if env:
		match weather:
			"rain":
				env.fog_density = 0.05
				env.volumetric_fog_density = 0.02
			"overcast":
				env.fog_density = 0.03
				env.volumetric_fog_density = 0.008
			_:
				env.fog_density = 0.018
				env.volumetric_fog_density = 0.006

func _spawn_herds() -> void:
	var count := 3
	for herd in count:
		var center := Vector3(_rng.randf_range(-60.0, 60.0), 0.0, _rng.randf_range(-60.0, 60.0))
		var members: Array = []
		for i in _rng.randi_range(3, 6):
			var body := MeshInstance3D.new()
			var capsule := CapsuleMesh.new()
			capsule.radius = 0.28
			capsule.height = 0.95
			body.mesh = capsule
			body.rotation_degrees = Vector3(90, 0, 0)
			body.position = Vector3(0, 0.42, 0)
			var mat := StandardMaterial3D.new()
			mat.albedo_color = Color(0.55, 0.42, 0.3).lerp(Color(0.7, 0.62, 0.5), _rng.randf())
			mat.roughness = 0.95
			body.material_override = mat
			body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			var animal := Node3D.new()
			animal.add_child(body)
			animal.position = center + Vector3(_rng.randf_range(-6, 6), 0, _rng.randf_range(-6, 6))
			_wild_root.add_child(animal)
			members.append(animal)
		wildlife.append({
			"members": members,
			"center": center,
			"target": center,
			"wait": _rng.randf_range(0.0, 4.0),
			"speed": _rng.randf_range(0.7, 1.5),
		})

func _tick_wildlife(delta: float) -> void:
	for herd in wildlife:
		var members: Array = herd.members
		if members.is_empty():
			continue
		herd.wait = float(herd.wait) - delta
		if float(herd.wait) <= 0.0:
			herd.wait = _rng.randf_range(3.0, 9.0)
			var c: Vector3 = herd.center
			herd.target = c + Vector3(_rng.randf_range(-14, 14), 0.0, _rng.randf_range(-14, 14))
		var target: Vector3 = herd.target
		for animal in members:
			var node: Node3D = animal
			var flat := target - node.global_position
			flat.y = 0.0
			if flat.length() > 0.4:
				var dir := flat.normalized()
				node.global_position += dir * float(herd.speed) * delta
				node.rotation.y = lerp_angle(node.rotation.y, atan2(dir.x, dir.z), 1.0 - exp(-4.0 * delta))
			if _terrain and _terrain.has_method("sample"):
				node.global_position.y = float(_terrain.sample(node.global_position.x, node.global_position.z))

func _scatter_nature() -> void:
	if _nature_root != null:
		return
	_nature_root = Node3D.new()
	_nature_root.name = "Nature"
	add_child(_nature_root)
	var rng := RandomNumberGenerator.new()
	rng.seed = NATURE_SEED
	var layers: Array[Dictionary] = [
		{"file": "tree_pine.glb", "count": 42, "kind": "tree", "radius": 0.36, "height": 4.6, "embed": 0.12, "shadow": true},
		{"file": "tree_acacia.glb", "count": 42, "kind": "tree", "radius": 0.34, "height": 4.0, "embed": 0.12, "shadow": true},
		{"file": "rock_boulder.glb", "count": 30, "kind": "rock", "size": Vector3(1.8, 1.4, 1.7), "embed": 0.10, "shadow": true},
		{"file": "rock_cliff.glb", "count": 30, "kind": "rock", "size": Vector3(3.2, 4.2, 2.8), "embed": 0.18, "shadow": true},
		{"file": "bush_fern.glb", "count": 130, "kind": "plant", "embed": 0.06, "shadow": false},
		{"file": "grass_tuft.glb", "count": 120, "kind": "plant", "embed": 0.04, "shadow": false},
	]
	for layer in layers:
		_scatter_layer(layer, rng)

func _scatter_layer(layer: Dictionary, rng: RandomNumberGenerator) -> void:
	var file_name := str(layer.get("file", ""))
	var asset := _load_nature_asset(file_name)
	if asset.is_empty():
		return
	var mesh := asset.get("mesh") as Mesh
	if mesh == null:
		return
	var count := int(layer.get("count", 0))
	if count <= 0:
		return
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh
	multimesh.instance_count = count
	multimesh.visible_instance_count = count
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Nature_" + file_name.get_basename()
	mmi.multimesh = multimesh
	var mat := asset.get("material") as Material
	if mat != null:
		mmi.material_override = mat
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bool(layer.get("shadow", true)) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_nature_root.add_child(mmi)
	var kind := str(layer.get("kind", ""))
	var embed := float(layer.get("embed", 0.1))
	for i in count:
		var pos := _random_nature_position(rng)
		pos.y = _terrain_height(pos.x, pos.z) - embed
		var s := rng.randf_range(0.75, 1.35)
		var basis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s, s))
		var xform := Transform3D(basis, pos)
		multimesh.set_instance_transform(i, xform)
		if kind == "tree" or kind == "rock":
			_add_nature_collision(kind, xform, layer)

func _random_nature_position(rng: RandomNumberGenerator) -> Vector3:
	var half := TERRAIN_SIZE * 0.5 - 6.0
	var x := 0.0
	var z := 0.0
	while true:
		x = rng.randf_range(-half, half)
		z = rng.randf_range(-half, half)
		if Vector2(x, z).length() >= CLEAR_RADIUS:
			break
	return Vector3(x, 0.0, z)

func _terrain_height(x: float, z: float) -> float:
	if _terrain and _terrain.has_method("sample"):
		return float(_terrain.sample(x, z))
	return 0.0

func _add_nature_collision(kind: String, xform: Transform3D, layer: Dictionary) -> void:
	var body := StaticBody3D.new()
	var shape_node := CollisionShape3D.new()
	var s := xform.basis.get_scale().x
	if kind == "tree":
		var capsule := CapsuleShape3D.new()
		capsule.radius = maxf(float(layer.get("radius", 0.4)) * s, 0.08)
		capsule.height = maxf(float(layer.get("height", 4.0)) * s, capsule.radius * 2.0)
		shape_node.shape = capsule
		body.position = xform.origin + Vector3(0.0, capsule.height * 0.5, 0.0)
	else:
		var box := BoxShape3D.new()
		var base_size: Vector3 = layer.get("size", Vector3(1.6, 1.2, 1.6))
		var box_size := Vector3(base_size.x * s, base_size.y * s, base_size.z * s)
		box.size = box_size
		shape_node.shape = box
		body.position = xform.origin + Vector3(0.0, box_size.y * 0.5, 0.0)
		body.rotation.y = xform.basis.get_euler().y
	body.add_child(shape_node)
	_nature_root.add_child(body)

func _load_nature_asset(file_name: String) -> Dictionary:
	if file_name.is_empty():
		return {}
	var path := NATURE_DIR + file_name
	if not ResourceLoader.exists(path):
		return {}
	var packed := load(path) as PackedScene
	if packed == null:
		return {}
	var root := packed.instantiate()
	if root == null:
		return {}
	var result := {}
	var mi := _find_mesh_instance(root)
	if mi != null and mi.mesh != null:
		result["mesh"] = mi.mesh
		var mat: Material = mi.material_override
		if mat == null and mi.mesh.get_surface_count() > 0:
			mat = mi.mesh.surface_get_material(0)
		if mat != null:
			result["material"] = mat
	root.free()
	return result

func _find_mesh_instance(node: Node) -> MeshInstance3D:
	var mi := node as MeshInstance3D
	if mi != null:
		return mi
	for child in node.get_children():
		var found := _find_mesh_instance(child)
		if found != null:
			return found
	return null

func is_night() -> bool:
	return time_of_day < 6.0 or time_of_day > 19.5
