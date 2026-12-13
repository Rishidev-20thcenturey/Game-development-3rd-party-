extends SceneTree
## Diagnostic stills in Main, not a substitute/turntable scene. --touch + Low
## uses mobile ink, grade and render scale. Run with --disable-render-loop:
## the 120 Hz simulation continues; we draw only the samples, not a video.

var game: Node
var main: Node
var mobile: Node
var views: Node
var out: String
var failures := 0
var headless := false


func _initialize() -> void:
	game = root.get_node("Game")
	mobile = root.get_node("Mobile")
	headless = DisplayServer.get_name() == "headless"
	out = OS.get_environment("GHOST_SHOTS")
	if not headless:
		DirAccess.make_dir_recursive_absolute(out)
	game.set_setting("quality", "low")
	game.set_setting("car_id", "sakura" if headless else "ghost_test")
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func _check(ok: bool, message: String) -> void:
	if not ok:
		push_error("GHOST: " + message)
		failures += 1


func _run() -> void:
	# Bound the test even when a script error interrupts a coroutine.
	create_timer(95.0).timeout.connect(func() -> void: quit(3))
	if not headless:
		RenderingServer.viewport_set_active(root.get_viewport_rid(), false)
		print("GHOST: ", RenderingServer.get_current_rendering_method(), " / ", RenderingServer.get_video_adapter_name())
	while game.state != game.State.MENU:
		await process_frame
	await create_timer(1.4).timeout
	main.ui.title._open_garage()
	await create_timer(2.0).timeout
	views = get_first_node_in_group(&"ghost_views")
	_check(game.menu_view == "garage" and main.menu_stage.garage_set() != null, "not in Hanami garage")
	if headless:
		await _switch_cars()
	else:
		_check(mobile.touch_enabled and views.is_visible_in_tree(), "missing Ghost inspection buttons")
		print("GHOST: ", root.size, " Low scale=", root.scaling_3d_scale)
		_telemetry("park")
		_shot("orbit")
		for i in range(1, views.buttons.size()):
			await _tap(views.buttons[i])
			_check(views.selected == i, "camera touch failed: %d" % i)
			_shot(views.VIEWS[i].to_lower())
	if not OS.get_cmdline_user_args().has("--garage-only"):
		if not headless:
			await _details()
		await _drive()
	print("GHOST: CAPTURE ", "PASS" if failures == 0 else "FAIL")
	game.request_quit(1 if failures else 0)


func _switch_cars() -> void:
	var garage: Control = main.ui.title._garage
	# Exercise actual garage arrivals and the return to the stock chip UI.
	for i in [1, 2, 0, 2]:
		garage.car_selector._choose(i)
		while main.menu_stage.arriving():
			await process_frame
		_check(game.current_car().id == game.CARS[i].id, "garage car switch")
		_check(views.visible == (i == 2) and garage.livery_picker.is_visible_in_tree() == (i != 2), "wrong picker")
		if i == 1:
			garage.livery_picker._choose(1)
			await create_timer(1.0).timeout
		if i == 0:
			_check(game.car_colors().name == "Momiji", "stock colour was not restored")


func _touch(index: int, point: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = index
	event.pressed = down
	event.position = point * Vector2(root.size) / root.get_visible_rect().size
	Input.parse_input_event(event)


func _tap(button: Button) -> void:
	var centre := button.get_global_rect().get_center()
	_touch(8, centre, true)
	await process_frame
	await process_frame
	_touch(8, centre, false)
	await create_timer(1.45).timeout


func _shot(label: String) -> void:
	if headless:
		return
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		label = "gl-" + label
	RenderingServer.viewport_set_active(root.get_viewport_rid(), true)
	RenderingServer.force_draw()
	RenderingServer.force_draw()
	var img := root.get_texture().get_image()
	_check(img != null and not img.is_empty() and img.save_webp(out.path_join(label + ".webp"), true, 0.86) == OK, label + " capture failed")
	RenderingServer.viewport_set_active(root.get_viewport_rid(), false)
	print("GHOST: shot ", label, " at ", Time.get_ticks_msec(), "ms")


func _details() -> void:
	# Match the old lens and -50 degree eye point for A/B, then two UI-free
	# inspection positions. Same car, environment, post and FX throughout.
	await _tap(views.buttons[0])
	_check(views.selected == 0, "return to orbit")
	var cine := main.cine as CineCamera
	cine.set_process(false)
	var radius := cine._garage_radius()
	cine.global_position = cine._garage_pos(cine._garage_spot, deg_to_rad(-50.0), radius)
	cine.look_at(cine._garage_spot.origin + Vector3.UP * cine.GARAGE_LOOK)
	cine.fov = cine.GARAGE_FOV
	cine.h_offset = -cine.GARAGE_SCREEN_X * cine._garage_half_width() * radius
	await process_frame
	_shot("match")
	_measure_model()
	main.ui.visible = false
	cine.h_offset = 0.0
	cine.fov = 34.0
	for pose in [["bonnet", 21.0, 3.3], ["tail", -148.0, 2.55]]:
		cine.global_position = cine._garage_pos(cine._garage_spot, deg_to_rad(pose[1]), 5.95, pose[2])
		cine.look_at(main.car.global_position + Vector3.UP * 0.43)
		await process_frame
		_shot(pose[0])
	main.ui.visible = true
	cine.set_process(true)


func _measure_model() -> void:
	# Same frame, first with the car visible, then hidden. Not a phone FPS test.
	var v := main.car.get_node("Visuals") as CarVisuals
	var counts: Array[Dictionary] = []
	RenderingServer.viewport_set_active(root.get_viewport_rid(), true)
	for show in [true, false]:
		v.visible = show
		for i in 3:
			RenderingServer.force_draw()
		counts.append(mobile.perf.census())
	v.visible = true
	RenderingServer.viewport_set_active(root.get_viewport_rid(), false)
	print("GHOST: scene with model ", counts[0], " without ", counts[1])
	var seen := {}
	var bytes := 0
	var formats := {}
	for mi in v.model.find_children("*", "MeshInstance3D", true, false):
		var tex: Texture2D = mi.mesh.surface_get_material(0).albedo_texture
		if tex != null and not seen.has(tex):
			seen[tex] = true
			var image := tex.get_image()
			var format := image.get_format()
			formats[format] = formats.get(format, 0) + 1
			bytes += image.get_data().size()
	print("GHOST: texture readback bytes=", bytes, " formats=", formats)


func _drive() -> void:
	main.ui.title._back_to_hub()
	await create_timer(1.6).timeout
	game.request_start("hanami", game.MODE_FREE_ROAM)
	while game.state != game.State.FREE_ROAM or not mobile.controls.active:
		await process_frame
	await create_timer(0.8).timeout
	var car := game.player_car as Car
	var start := car.global_transform
	_check(car == main.car and car.controlled_by_player and game.current_car().id == "ghost_test", "no player Ghost")
	var gas: Vector2 = mobile.controls.button_center("throttle")
	var right: Vector2 = mobile.controls.button_center("right")
	var brake: Vector2 = mobile.controls.button_center("brake")
	# Rigid mount in the interpolated body space. An independent camera
	# sampled one frame early misses the wheel at driving speeds.
	var cam := Camera3D.new()
	car.add_child(cam)
	cam.position = Vector3(2.18, 0.49, -1.92)
	cam.look_at(car.to_global(Vector3(0.78, 0.39, -1.27)), car.global_basis.y)
	cam.reset_physics_interpolation()
	cam.fov = 38
	cam.make_current()
	main.ui.visible = false
	mobile.controls.visible = false
	_touch(0, gas, true)
	await create_timer(0.40).timeout
	# Track the right-front hub. No wheel posing, no teleport and no freeze.
	for k in 3:
		if k == 2:
			_touch(1, right, true)
			await create_timer(0.13).timeout
		await process_frame
		_telemetry("wheel%d" % k)
		_shot("wheel%d" % k)
	_check(car.wheels[1].steer_angle > 0.08 and car.wheels[3].steer_angle == 0.0, "front-only right steering")
	_touch(1, right, false)
	var left: Vector2 = mobile.controls.button_center("left")
	await create_timer(0.09).timeout
	_touch(1, left, true)
	await create_timer(0.09).timeout
	_touch(1, left, false)
	main.chase.make_current()
	main.ui.visible = true
	mobile.controls.visible = true
	await create_timer(1.65).timeout
	var forward := (car.global_position - start.origin).dot(-start.basis.z)
	_check(forward > 4.0 and car.speed_kmh > 22.0 and car.wheels[1].spin_speed > 0.0, "not rolling forwards")
	_telemetry("drive")
	_shot("drive")
	var tail := main.fx._tail[0] as ShaderMaterial
	var idle: float = tail.get_shader_parameter("emission_energy")
	_touch(0, gas, false)
	_touch(2, brake, true)
	await create_timer(0.28).timeout
	var lit: float = tail.get_shader_parameter("emission_energy")
	_check(lit > idle + 0.5, "brake light did not brighten")
	_shot("brake")
	_touch(2, brake, false)
	print("GHOST: free roam forward %.2fm; rear emission %.2f -> %.2f" % [forward, idle, lit])
	await _cross_bridge(car, cam)


func _cross_bridge(car: Car, cam: Camera3D) -> void:
	# Hand the same car to the route follower; do not pose it on the road.
	car.controlled_by_player = false
	main._attach_autopilot(0.84, 115.0)
	var track := main.map.track as Track
	for metres in [150, 224]:
		if metres == 224:
			main.ui.visible = false
			mobile.controls.visible = false
			cam.position = Vector3(3.15, 1.72, 5.10)
			cam.look_at(car.to_global(Vector3(0.0, 0.55, -0.65)), car.global_basis.y)
			cam.fov = 36
			cam.make_current()
		var progress := 0.0
		while progress < metres:
			await process_frame
			progress = track.progress_of(track.nearest(car.global_position), car.global_position)
		_check(progress < metres + 5.0 and car.speed_kmh > 5.0, "route follower lost")
		var label := "bridge" if metres == 150 else "bend"
		_telemetry("bot-" + label)
		_shot(label)


func _telemetry(label: String) -> void:
	var car := main.car as Car
	var gaps := PackedStringArray()
	for i in 4:
		var w: WheelState = car.wheels[i]
		var tyre := car.find_child("Tyre_" + ["FL", "FR", "RL", "RR"][i], true, false) as MeshInstance3D
		var verts: PackedVector3Array = tyre.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var xf := tyre.global_transform
		var gap := INF
		for p in verts:
			gap = minf(gap, (xf * p - w.contact_point).dot(w.contact_normal))
		gaps.append("%.1f" % (gap * 1000.0))
		_check(w.contact and absf(gap) < 0.03, label + " tread/contact discrepancy on wheel %d: %.3f m" % [i, gap])
	print("GHOST: %s %.1f km/h FR steer=%.1f spin=%.1f degrees; tread to contact plane mm %s" % [label,
			car.speed_kmh, rad_to_deg(car.wheels[1].steer_angle), rad_to_deg(car.wheels[1].spin_angle), gaps])
