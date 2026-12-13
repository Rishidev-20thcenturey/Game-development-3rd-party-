extends SceneTree
## Headless checks for the isolated blockout. Does not imply a visual or gameplay pass.
func _initialize() -> void:
    _run.call_deferred()

func _run() -> void:
    var world := (load("res://s3/s3_world.gd") as GDScript).new() as Node3D
    root.add_child(world)
    await physics_frame
    await physics_frame
    var samples: Array[Vector3] = world.path
    assert(samples.size() == 305)
    var space := world.get_world_3d().direct_space_state
    for i in range(3, samples.size() - 3, 6):
        var p := samples[i]
        var query := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 3, p + Vector3.DOWN * 8, 1)
        var hit := space.intersect_ray(query)
        if hit.is_empty() or absf(hit.position.y - p.y) > 1.0:
            push_error("S3: missing or misplaced road collision at %d: %s" % [i, hit])
            quit(1)
            return
    print("S3 CHECK: %d samples; road collision verified at 50 points" % samples.size())
    var car := (load("res://scenes/car/car.tscn") as PackedScene).instantiate() as Car
    root.add_child(car)
    await physics_frame
    var heading := (samples[5] - samples[2]).normalized()
    car.place_at_rest(Transform3D(Basis.looking_at(heading, Vector3.UP), samples[3] + Vector3.UP * 0.2))
    for i in 120:
        await physics_frame
    if car.global_position.y < samples[3].y - 2.0:
        push_error("S3: car fell through road")
        quit(1)
        return
    print("S3 CHECK: Sakura remains on start surface for 120 physics ticks")
    print("S3 CHECK: PASS")
    car.queue_free()
    world.queue_free()
    await process_frame
    quit(0)
