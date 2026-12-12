extends SceneTree
## Internal rendered review, not a gameplay pass.
func _initialize() -> void:
    _run.call_deferred()

func _run() -> void:
    var world := (load("res://s3/s3_world.gd") as GDScript).new() as Node3D
    root.add_child(world)
    await physics_frame
    var points: Array[Vector3] = world.path
    var car := (load("res://scenes/car/car.tscn") as PackedScene).instantiate() as Car
    root.add_child(car)
    await physics_frame
    var cam := Camera3D.new()
    cam.fov = 58
    root.add_child(cam)
    cam.current = true
    var shots := [3, 120, 245]
    for i in shots:
        var forward := (points[i + 2] - points[i - 2]).normalized()
        var pose := Transform3D(Basis.looking_at(forward, Vector3.UP), points[i] + Vector3.UP * 0.2)
        car.place_at_rest(pose)
        car.freeze = true
        CarLook.apply(car)
        cam.position = points[i] - forward * 12.0 + Vector3.UP * 5.0
        cam.look_at(points[i] + forward * 14.0 + Vector3.UP * 1.3, Vector3.UP)
        world.move_weather(points[i])
        for frame in 12:
            await process_frame
        var image := root.get_texture().get_image()
        var name := "s3-%03d.png" % i
        if image == null or image.save_png(OS.get_environment("S3_SHOTS").path_join(name)) != OK:
            push_error("S3 capture failed " + name)
            quit(1)
            return
        print("S3 CAPTURE: " + name)
    car.queue_free()
    world.queue_free()
    cam.queue_free()
    await process_frame
    quit(0)
