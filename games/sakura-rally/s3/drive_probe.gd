extends SceneTree
## Experimental bot traversal: it reports what happened; not a race or human pass.
func _initialize() -> void:
    _run.call_deferred()

func _run() -> void:
    var world := (load("res://s3/s3_world.gd") as GDScript).new() as Node3D
    root.add_child(world)
    await physics_frame
    var samples: Array[Vector3] = world.path
    var car := (load("res://scenes/car/car.tscn") as PackedScene).instantiate() as Car
    root.add_child(car)
    await physics_frame
    var heading := (samples[5] - samples[2]).normalized()
    car.place_at_rest(Transform3D(Basis.looking_at(heading, Vector3.UP), samples[3] + Vector3.UP * 0.2))
    var curve := Curve3D.new()
    for p in samples:
        curve.add_point(p + Vector3.UP * 0.2)
    var driver := Autopilot.new()
    driver.curve = curve
    driver.closed = false
    driver.speed_scale = 0.65
    driver.max_speed_kmh = 80.0
    car.add_child(driver)
    var peak := 0.0
    var max_error := 0.0
    for tick in 48000:
        await physics_frame
        peak = maxf(peak, driver.progress)
        max_error = maxf(max_error, absf(driver.lateral_error))
        if driver.progress >= driver.length - 20.0 and driver.length > 3000:
            print("S3 DRIVE: arrived at %.1f/%.1fm in %.1fs; max lateral %.1fm" % [driver.progress, driver.length, tick / 120.0, max_error])
            car.queue_free()
            world.queue_free()
            await process_frame
            quit(0)
            return
    print("S3 DRIVE: incomplete; peak %.1f/%.1fm, max lateral %.1fm, position %s" % [peak, driver.length, max_error, car.global_position])
    quit(2)
