extends Node3D

## Açık dünya katmanı: gündüz/gece döngüsü, hava durumu, yaban hayatı ve
## uzak mesafe LOD yönetimi. DigWorld tarafından kurulur, kendi sürecini sürer.

const DAY_LENGTH := 600.0  ## saniyede tam bir gün (gerçekçi tempo)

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

func is_night() -> bool:
	return time_of_day < 6.0 or time_of_day > 19.5
