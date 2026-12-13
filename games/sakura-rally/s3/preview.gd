extends SceneTree
## Standalone keyboard/gamepad test, not the main game menu or Android export.
var car: Car
var camera: Camera3D
var world: Node3D
var samples: Array[Vector3]
var label: Label
var elapsed := 0.0
var checkpoint := 0
var finished := false
const GATES := [50, 100, 150, 200, 250, 302]

func _initialize() -> void:
    _setup.call_deferred()

func _setup() -> void:
    world = (load("res://s3/s3_world.gd") as GDScript).new() as Node3D
    root.add_child(world)
    await physics_frame
    samples = world.path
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
    var layer := CanvasLayer.new()
    root.add_child(layer)
    label = Label.new()
    label.position = Vector2(24, 20)
    label.add_theme_font_size_override("font_size", 20)
    label.add_theme_color_override("font_color", Color("edf3fa"))
    label.add_theme_color_override("font_outline_color", Color("182238"))
    label.add_theme_constant_override("outline_size", 5)
    layer.add_child(label)
    print("S3: preview ready; use the game's keyboard controls")

func _process(delta: float) -> bool:
    if is_instance_valid(car) and is_instance_valid(camera):
        var back := car.global_basis.z
        back.y = 0
        back = back.normalized()
        camera.global_position = car.global_position + back * 9.0 + Vector3.UP * 4.0
        camera.look_at(car.global_position + Vector3.UP * 1.0 - back * 5.0, Vector3.UP)
        world.move_weather(car.global_position)
        if not finished:
            elapsed += delta
            var target: Vector3 = samples[GATES[checkpoint]]
            if Vector2(car.global_position.x - target.x, car.global_position.z - target.z).length() < 15.0:
                checkpoint += 1
                if checkpoint == GATES.size():
                    finished = true
        var status := "FINISH" if finished else "CHECKPOINT %d / %d" % [checkpoint, GATES.size()]
        label.text = "S3  ·  SNOW MOUNTAIN   [DEVELOPMENT TEST]\n%s   %.1f s   %d km/h\nKeyboard/gamepad · Esc quits" % [status, elapsed, int(car.speed_kmh)]
    if Input.is_action_just_pressed(&"ui_cancel"):
        quit()
    return false
