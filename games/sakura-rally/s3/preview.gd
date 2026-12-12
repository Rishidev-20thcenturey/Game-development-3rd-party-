extends SceneTree
## Standalone desktop development preview; not the game's menu, UI or Android export.
var car: Car
var camera: Camera3D

func _initialize() -> void:
    _setup.call_deferred()

func _setup() -> void:
    var world := (load("res://s3/s3_world.gd") as GDScript).new() as Node3D
    root.add_child(world)
    await physics_frame
    var samples: Array[Vector3] = world.path
    car = (load("res://scenes/car/car.tscn") as PackedScene).instantiate() as Car
    root.add_child(car)
    await physics_frame
    var heading := (samples[5] - samples[2]).normalized()
    car.place_at_rest(Transform3D(Basis.looking_at(heading, Vector3.UP), samples[3] + Vector3.UP * 0.2))
    CarLook.apply(car)
    car.controlled_by_player = true
    camera = Camera3D.new()
    camera.fov = 65.0
    root.add_child(camera)
    camera.current = true
    print("S3: preview ready; use the game's keyboard controls")

func _process(_delta: float) -> bool:
    if is_instance_valid(car) and is_instance_valid(camera):
        var back := car.global_basis.z
        back.y = 0
        back = back.normalized()
        camera.global_position = car.global_position + back * 9.0 + Vector3.UP * 4.0
        camera.look_at(car.global_position + Vector3.UP * 1.0 - back * 5.0, Vector3.UP)
    return false
