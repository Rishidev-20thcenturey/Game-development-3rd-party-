extends SceneTree
## Isolated prototype validation and screenshot; no paid executable is published.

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
	var scene := load("res://scenes/car/car_komorebi_suv.tscn") as PackedScene
	if scene == null:
		_fail("SUV scene failed to load")
		return
	var world := Node3D.new()
	root.add_child(world)
	var car := scene.instantiate() as Node3D
	world.add_child(car)
	await process_frame
	await process_frame
	var visual = car.get_node_or_null("Visuals")
	if visual == null or visual.using_placeholder or visual.model == null:
		_fail("SUV fell back to placeholder")
		return
	for part in ["Body", "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"]:
		if visual.model.find_child(part, true, false) == null:
			_fail("Missing model node " + part)
			return
	print("SUV PROBE: PASS catalogue, model and four wheel pivots")
	quit(0)
