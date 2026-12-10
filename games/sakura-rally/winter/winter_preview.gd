extends SceneTree
## Capture the actual Hanami road and original playable car in the winter experiment.
const MapLapRunner := preload("res://tools/physics/map_lap_runner.gd")

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	print("WINTER PREVIEW: building map")
	var world := await MapLapRunner.build_map(self, "hanami")
	print("WINTER PREVIEW: map ready")
	var game := root.get_node("Game")
	var car := (load(str(game.get_car("sakura")["scene"])) as PackedScene).instantiate() as Car
	root.add_child(car)
	car.place_at_rest(world.spawn)
	car.freeze = true
	CarLook.apply(car)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.global_position = world.spawn.origin + world.spawn.basis * Vector3(5.5, 3.6, 9.0)
	cam.look_at(world.spawn.origin + Vector3(0, 0.9, 0) - world.spawn.basis.z * 8.0, Vector3.UP)
	cam.fov = 55
	cam.current = true
	for i in 3:
		await process_frame
	var img := root.get_texture().get_image()
	if img == null or img.is_empty() or img.save_png(ProjectSettings.globalize_path("res://winter_preview.png")) != OK:
		push_error("WINTER PREVIEW: capture failed")
		quit(1)
		return
	print("WINTER PREVIEW: saved actual Hanami route")
	quit(0)
