extends SceneTree
## Staged software-rendered views in the actual full-game MapWorld, not phone
## screenshots or a playthrough. CI only; does not replace the main scene.
const Runner := preload("res://tools/physics/map_lap_runner.gd")

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	root.size = Vector2i(960, 540)
	var map := await Runner.build_map(self, "snow")
	var game := root.get_node("Game")
	var car := (load(str(game.get_car("sakura")["scene"])) as PackedScene).instantiate() as Car
	root.add_child(car)
	car.controlled_by_player = false
	CarLook.apply(car)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	camera.fov = 68.0
	root.add_child(PostFX.new())
	var dir := OS.get_environment("S3_SHOTS")
	DirAccess.make_dir_recursive_absolute(dir)
	for i in 4:
		var xf := map.track.transform_at_progress(map.track.length * float(i) / 4.0, 0.0, 0.6)
		car.place_at_rest(xf)
		car.freeze = true
		var forward := -xf.basis.z
		camera.global_position = xf.origin - forward * 7.5 + Vector3.UP * 2.8
		camera.look_at(xf.origin + forward * 12.0 + Vector3.UP * 0.8)
		for frame in 20:
			await process_frame
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		image.save_png(dir.path_join("snow_%d.png" % i))
		print("S3 staged view ", i)
	quit()
