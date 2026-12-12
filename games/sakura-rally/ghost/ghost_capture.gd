extends SceneTree
## Diagnose the previous integration, in the actual garage with its lighting, ink, and grade.
var game: Node
var main: Node
var out: String

func _initialize() -> void:
	game = root.get_node("Game")
	game.set_setting("quality", "low")
	game.set_setting("car_id", "ghost_test")
	root.size = Vector2i(1440, 900)
	out = OS.get_environment("GHOST_SHOTS")
	DirAccess.make_dir_recursive_absolute(out)
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	RenderingServer.viewport_set_active(root.get_viewport_rid(), false)
	_run.call_deferred()

func _run() -> void:
	print("GHOST: ", RenderingServer.get_current_rendering_method(), " / ", RenderingServer.get_video_adapter_name())
	while game.state != game.State.MENU:
		await process_frame
	await create_timer(2.0).timeout
	main.ui.title._open_garage()
	await create_timer(4.0).timeout
	var camera := main.cine as CineCamera
	camera.set_process(false)
	camera._garage_zoom = 1.0
	camera._garage_arc = Vector2(deg_to_rad(-50.0), 0)
	camera._garage(0.0)
	print("GHOST: garage=", game.menu_view, " quality=", game.get_setting("quality"), " scale=", root.scaling_3d_scale)
	await _shot("old")
	var v := main.car.get_node("Visuals") as CarVisuals
	var seen := {}
	for node in v.model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		for s in mi.mesh.get_surface_count():
			var base := mi.mesh.surface_get_material(s) as StandardMaterial3D
			var active := mi.get_active_material(s) as ShaderMaterial
			var tex := base.albedo_texture
			if not seen.has(base):
				var size_ := str(tex.get_size()) if tex else "none"
				print("SRC ", base.resource_name, " ", base.albedo_color, " tex=", size_, " metallic=", base.metallic," roughness=",base.roughness," alpha=",base.transparency, " -> ", active.get_shader_parameter("albedo"), " use_texture=",active.get_shader_parameter("use_texture"))
				seen[base] = true
			mi.set_surface_override_material(s, null)
	await _shot("native")
	main.ui.visible = false
	camera.h_offset = 0.0
	for item in [["front", 16, 3.4], ["side", -83, 1.4], ["rear", -157, 2.6]]:
		camera.global_position = camera._garage_pos(camera._garage_spot, deg_to_rad(item[1]), 5.7, item[2])
		camera.look_at(main.car.global_position + Vector3.UP * 0.6)
		camera.fov = 27
		await _shot(item[0])
	print("GHOST: CAPTURE PASS")
	game.request_quit(0)

func _shot(label: String) -> void:
	RenderingServer.viewport_set_active(root.get_viewport_rid(), true)
	for i in 3:
		await process_frame
		RenderingServer.force_draw()
	var img := root.get_texture().get_image()
	if img == null or img.is_empty() or img.save_webp(out.path_join(label+".webp"), true, 0.90) != OK:
		push_error("Empty frame " + label)
		quit(2)
	RenderingServer.viewport_set_active(root.get_viewport_rid(), false)
	print("GHOST: SHOT ",label," ",img.get_size(), " at ", Time.get_ticks_msec())
