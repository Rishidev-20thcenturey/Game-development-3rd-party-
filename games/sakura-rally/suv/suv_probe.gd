extends SceneTree
## Isolated prototype checks: catalogue, visuals, livery and a straight-line physics smoke test.

func _initialize() -> void:
	_run.call_deferred()

func _fail(message: String) -> void:
	push_error("SUV PROBE: " + message)
	quit(1)

func _run() -> void:
	var game = root.get_node_or_null("Game")
	if game == null or game.get_car("komorebi_suv").get("id", "") != "komorebi_suv":
		_fail("SUV missing from Game.CARS")
		return
	var previous_car: String = game.get_setting("car_id")
	game.set_setting("car_id", "komorebi_suv")
	if game.current_car().get("id", "") != "komorebi_suv":
		_fail("SUV cannot be selected")
		return
	game.set_setting("car_id", previous_car)
	var scene := load("res://scenes/car/car_komorebi_suv.tscn") as PackedScene
	if scene == null:
		_fail("SUV scene failed to load")
		return
	var world := Node3D.new()
	root.add_child(world)
	var ground := StaticBody3D.new()
	ground.collision_layer = 1
	ground.collision_mask = 0
	var collision := CollisionShape3D.new()
	var plane := BoxShape3D.new()
	plane.size = Vector3(200, 1, 200)
	collision.shape = plane
	collision.position.y = -0.5
	ground.add_child(collision)
	world.add_child(ground)
	var car := scene.instantiate() as Car
	car.position.y = 0.15
	car.always_automatic = true
	world.add_child(car)
	await process_frame
	await process_frame
	var visual := car.get_node_or_null("Visuals") as CarVisuals
	if visual == null or visual.using_placeholder or visual.model == null:
		_fail("SUV fell back to placeholder")
		return
	for part in ["Body", "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"]:
		if visual.model.find_child(part, true, false) == null:
			_fail("Missing model node " + part)
			return
	var lights := CarLook.apply(car)
	car.set_livery(Color("a8273f"), Color("e5e1d7"))
	if lights.head.is_empty() or lights.tail.is_empty():
		_fail("Game toon converter did not bind head and tail lights")
		return
	for i in 120:
		await physics_frame
	if car.grounded_wheels < 2:
		_fail("SUV did not settle on the ground")
		return
	var start := car.global_position
	car.input_throttle = 1.0
	for i in 300:
		await physics_frame
	if not car.global_position.is_finite() or not car.linear_velocity.is_finite():
		_fail("SUV physics became non-finite")
		return
	if car.global_position.distance_to(start) < 3.0 or absf(car.speed_kmh) < 5.0:
		_fail("SUV did not accelerate on test surface")
		return
	if car.global_transform.basis.y.dot(Vector3.UP) < 0.7:
		_fail("SUV tipped over on the straight test")
		return
	print("SUV PROBE: PASS selectable car, model, pivots, livery/lights and straight acceleration; %.1fm, %.1fkm/h" % [car.global_position.distance_to(start), car.speed_kmh])
	quit(0)
