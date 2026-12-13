extends SceneTree
## Non-visual contract checks. The separate rendered test drives Main's real
## menu and touch layer; this probe alone cannot tell us how anything looks.

const CORNERS := ["FL", "FR", "RL", "RR"]
var failures := 0


func _initialize() -> void:
	_run.call_deferred()


func _check(ok: bool, message: String) -> void:
	if not ok:
		push_error("GHOST: " + message)
		failures += 1


func _run() -> void:
	var game := root.get_node("Game")
	var previous: int = game.get_setting("car_color")
	game.set_setting("car_id", "ghost_test")
	_check(game.current_car().id == "ghost_test" and game.car_colors().name == "Ghost", "not selectable")
	var car := _spawn(game.current_car())
	var visuals := car.get_node("Visuals") as CarVisuals
	_check(not visuals.using_placeholder and visuals.body != null, "missing imported body")
	var lights := CarLook.apply(car)
	_check(lights.tail.size() == 1 and lights.head.size() == 1, "LED and brake light binding")
	var second := _spawn(game.current_car())
	var other := CarLook.apply(second)
	_check(lights.tail[0] != other.tail[0], "brake material shared between cars")
	car.set_livery(Color.MAGENTA, Color.GREEN)
	_check_finish(visuals)
	_check_wheels(car, visuals)
	for id: String in ["sakura", "hayate"]:
		game.set_setting("car_id", id)
		_check(game.get_setting("car_color") == previous, "changed saved stock livery")
		_check_stock(_spawn(game.current_car()), id)
	if failures == 0:
		print("GHOST PROBE: PASS selection, imported materials, wheel geometry, calipers, stock cars")
	game.request_quit(1 if failures else 0)


func _spawn(entry: Dictionary) -> Car:
	var car := (load(entry.scene) as PackedScene).instantiate() as Car
	car.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(car)
	return car


func _check_stock(car: Car, id: String) -> void:
	var lights := CarLook.apply(car)
	_check(not lights.tail.is_empty() and not lights.head.is_empty(), id + " lights")
	car.set_livery(Color.RED, Color.BLUE)
	var paints := {}
	for m in car.get_node("Visuals").find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mat: Material = m.get_active_material(s)
			if mat.resource_name in ["Paint", "Paint2"]:
				_check(mat is ShaderMaterial and mat.shader.resource_path == "res://shaders/toon.gdshader", id + " shader")
				paints[mat.resource_name] = mat.get_shader_parameter("albedo")
	_check(paints.get("Paint") == Color.RED and paints.get("Paint2") == Color.BLUE, id + " stock livery")


func _check_finish(v: CarVisuals) -> void:
	var images := {}
	var textured := 0
	var pixels := 0
	var surfaces := 0
	var triangles := 0
	var found := {}
	for node in v.model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var box := v._relative(mi) * mi.get_aabb()
		for s in mi.mesh.get_surface_count():
			surfaces += 1
			triangles += mi.mesh.surface_get_array_index_len(s) / 3
			var base := mi.mesh.surface_get_material(s) as BaseMaterial3D
			var actual := mi.get_active_material(s)
			var key := base.resource_name
			found[key] = true
			if base.albedo_texture != null:
				textured += 1
				var tex := base.albedo_texture
				var bound: Texture2D = actual.albedo_texture if actual is BaseMaterial3D else actual.get_shader_parameter("albedo_texture")
				_check(bound == tex, key + " lost original albedo texture")
				if not images.has(tex):
					images[tex] = true
					pixels += tex.get_width() * tex.get_height()
			match key:
				"Ghost Black", "Ghost White":
					var tint: Color = actual.albedo_color if actual is BaseMaterial3D else actual.get_shader_parameter("albedo")
					var black := key == "Ghost Black"
					_check(absf(tint.srgb_to_linear().r - (0.008 if black else 0.78)) < 0.002, key + " tint/livery")
					_check(box.position.x > -0.002 if black else box.end.x < 0.002, key + " wrong side")
				"Mesheswindows1Mtl", "Meshesheadlight51Mtl":
					_check(actual is BaseMaterial3D and actual.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED, key + " opaque")
				"Meshespiggrill1Mtl":
					_check(box.end.z < Car.FRONT_AXLE_Z, "grille not facing forward")
				"Meshesredlight1Mtl":
					_check(box.position.z > Car.REAR_AXLE_Z, "tail not behind the rear axle")
	_check(found.size() == 27 and textured == 21 and images.size() == 8, "material/image loss or unexpected duplicates")
	print("GHOST: %d surfaces, %d indexed triangles, %d maps / %d base pixels, %d textured surfaces" % [surfaces, triangles, images.size(), pixels, textured])


func _check_wheels(car: Car, v: CarVisuals) -> void:
	for i in 4:
		var wheel: WheelState = car.wheels[i]
		var id: String = CORNERS[i]
		var tyre := v.model.find_child("Tyre_" + id, true, false) as MeshInstance3D
		var rim := v.model.find_child("Rim_" + id, true, false) as MeshInstance3D
		var brake := v.model.find_child("Brake_" + id, true, false) as MeshInstance3D
		var box := v._relative(tyre) * tyre.get_aabb()
		_check(box.get_center().distance_to(wheel.rest_position) < 0.002 and absf(box.position.y) < 0.002, id + " rest/contact fit")
		_check(absf(box.size.z * 0.5 - Car.WHEEL_RADIUS) < 0.002, id + " radius")
		var brake_up := v._relative(brake).basis.y
		wheel.steer_angle = 0.25 if i < 2 else 0.0
		wheel.spin_angle = PI / 2.0
		wheel.offset_y = 0.03
		v._physics_process(1.0 / 120.0)
		var turn := Basis(Vector3.UP, -wheel.steer_angle)
		for mi in [rim, tyre]:
			var rel := v._relative(mi)
			_check(rel.basis.y.is_equal_approx(turn * Vector3.FORWARD), id + " wrong spin or steer")
			_check(rel.origin.is_equal_approx(wheel.rest_position + Vector3.UP * wheel.offset_y), id + " suspension")
		var cal := v._relative(brake)
		_check(cal.basis.y.is_equal_approx(brake_up) and cal.basis.z.is_equal_approx(turn.z), id + " caliper must steer but not spin")
		_check(cal.origin.is_equal_approx(v._relative(tyre).origin), id + " caliper off centre")
