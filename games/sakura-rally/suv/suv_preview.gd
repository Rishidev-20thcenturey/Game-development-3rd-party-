extends SceneTree
## Studio-style prototype render of the actual SUV scene, not gameplay footage.

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var world := Node3D.new()
	root.add_child(world)
	var environment := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("b8c9d4")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("eaf0fa")
	env.ambient_light_energy = 0.8
	environment.environment = env
	world.add_child(environment)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.light_energy = 1.5
	sun.shadow_enabled = false
	world.add_child(sun)
	var floor_node := MeshInstance3D.new()
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(20, 20)
	floor_node.mesh = floor_mesh
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color("77818c")
	floor_node.material_override = floor_mat
	world.add_child(floor_node)
	var car := (load("res://scenes/car/car_komorebi_suv.tscn") as PackedScene).instantiate() as RigidBody3D
	car.freeze = true
	car.livery_primary = Color("b71932")
	world.add_child(car)
	var camera := Camera3D.new()
	camera.position = Vector3(5.0, 2.9, -6.4)
	camera.fov = 32
	world.add_child(camera)
	camera.look_at(Vector3(0, 0.8, 0), Vector3.UP)
	camera.current = true
	# Multiple angles expose silhouette and rear details that a single hero view hides.
	var views := [
		{"file": "suv_preview.png", "position": Vector3(5.0, 2.9, -6.4)},
		{"file": "suv_side.png", "position": Vector3(8.5, 1.6, 0)},
		{"file": "suv_rear.png", "position": Vector3(5.0, 2.9, 6.4)},
		{"file": "suv_front.png", "position": Vector3(0, 1.9, -8.5)},
	]
	for view in views:
		camera.position = view["position"]
		camera.look_at(Vector3(0, 0.8, 0), Vector3.UP)
		for i in 15:
			await process_frame
		var image := root.get_texture().get_image()
		if image == null or image.is_empty():
			push_error("SUV PREVIEW: failed to get image")
			quit(1)
			return
		var result := image.save_png(ProjectSettings.globalize_path("res://" + view["file"]))
		if result != OK:
			push_error("SUV PREVIEW: failed to write " + view["file"])
			quit(1)
			return
		print("SUV PREVIEW: saved " + view["file"])
	quit(0)
