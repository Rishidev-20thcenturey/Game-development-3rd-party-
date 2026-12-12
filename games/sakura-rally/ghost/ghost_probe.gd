extends SceneTree

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var game = root.get_node("Game")
	if game.get_car("ghost_test").get("id", "") != "ghost_test":
		push_error("GHOST: missing garage entry")
		quit(1)
		return
	var car := (load("res://scenes/car/car_ghost_test.tscn") as PackedScene).instantiate() as Car
	root.add_child(car)
	await process_frame
	await process_frame
	var v := car.get_node("Visuals") as CarVisuals
	if v.using_placeholder or v.body == null:
		push_error("GHOST: missing model or body")
		quit(1)
		return
	for i in 4:
		var node := v._wheel_nodes[i]
		if node == null:
			push_error("GHOST: wheel missing %d" % i)
			quit(1)
			return
		var before := node.transform.basis
		car.wheels[i].spin_angle = 0.45
		v._physics_process(1.0 / 120.0)
		if node.transform.basis.is_equal_approx(before):
			push_error("GHOST: wheel %d did not spin" % i)
			quit(1)
			return
		print("GHOST: wheel %d pivot=%s" % [i, v._wheel_rest[i].origin])
	print("GHOST PROBE: PASS (selection, imported body and wheel pivot spin)")
	quit(0)
