extends Node3D
## Isolated S3 test app. It intentionally does not alter the main game's campaign.
const GATES := [50, 100, 150, 200, 250, 302]
var car: Car
var camera: Camera3D
var world: Node3D
var samples: Array[Vector3]
var label: Label
var elapsed := 0.0
var checkpoint := 0
var finished := false
var buttons: Array[TouchScreenButton] = []

func _ready() -> void:
    _setup.call_deferred()

func _setup() -> void:
    world = (load("res://s3/s3_world.gd") as GDScript).new() as Node3D
    add_child(world)
    await get_tree().physics_frame
    samples = world.path
    car = (load("res://scenes/car/car.tscn") as PackedScene).instantiate() as Car
    add_child(car)
    await get_tree().physics_frame
    var heading := (samples[5] - samples[2]).normalized()
    car.place_at_rest(Transform3D(Basis.looking_at(heading, Vector3.UP), samples[3] + Vector3.UP * 0.2))
    CarLook.apply(car)
    car.controlled_by_player = true
    camera = Camera3D.new()
    camera.fov = 65.0
    add_child(camera)
    camera.current = true
    var layer := CanvasLayer.new()
    add_child(layer)
    label = Label.new()
    label.position = Vector2(24, 20)
    label.add_theme_font_size_override("font_size", 20)
    label.add_theme_color_override("font_color", Color("edf3fa"))
    label.add_theme_color_override("font_outline_color", Color("182238"))
    label.add_theme_constant_override("outline_size", 5)
    layer.add_child(label)
    for definition in [["LEFT", "steer_left"], ["RIGHT", "steer_right"], ["BRAKE", "brake"], ["GAS", "throttle"], ["RESET", "reset_car"]]:
        var b := TouchScreenButton.new()
        b.action = definition[1]
        b.texture_normal = _button_texture(Color(0.11, 0.16, 0.24, 0.72))
        b.texture_pressed = _button_texture(Color(0.36, 0.46, 0.56, 0.92))
        layer.add_child(b)
        var text := Label.new()
        text.text = definition[0]
        text.position = Vector2(0, 28)
        text.size = Vector2(130, 38)
        text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        text.add_theme_font_size_override("font_size", 21)
        text.add_theme_color_override("font_color", Color.WHITE)
        text.mouse_filter = Control.MOUSE_FILTER_IGNORE
        b.add_child(text)
        buttons.append(b)
    _layout()
    get_viewport().size_changed.connect(_layout)
    print("S3 MOBILE: ready; stage prototype")

func _button_texture(color: Color) -> ImageTexture:
    var img := Image.create(130, 90, false, Image.FORMAT_RGBA8)
    img.fill(color)
    return ImageTexture.create_from_image(img)

func _layout() -> void:
    if buttons.size() != 5:
        return
    var size := get_viewport().get_visible_rect().size
    buttons[0].position = Vector2(25, size.y - 110)
    buttons[1].position = Vector2(165, size.y - 110)
    buttons[2].position = Vector2(size.x - 290, size.y - 110)
    buttons[3].position = Vector2(size.x - 150, size.y - 110)
    buttons[4].position = Vector2(size.x - 150, 20)

func _process(delta: float) -> void:
    if not is_instance_valid(car) or not is_instance_valid(camera):
        return
    var back := car.global_basis.z
    back.y = 0.0
    back = back.normalized()
    camera.global_position = car.global_position + back * 9.0 + Vector3.UP * 4.0
    camera.look_at(car.global_position + Vector3.UP - back * 5.0, Vector3.UP)
    world.move_weather(car.global_position)
    if not finished:
        elapsed += delta
        var target: Vector3 = samples[GATES[checkpoint]]
        if Vector2(car.global_position.x - target.x, car.global_position.z - target.z).length() < 15.0:
            checkpoint += 1
            if checkpoint == GATES.size():
                finished = true
    var status := "FINISH" if finished else "CHECKPOINT %d / %d" % [checkpoint, GATES.size()]
    label.text = "S3 SNOW MOUNTAIN  ·  TEST\n%s   %.1f s   %d km/h" % [status, elapsed, int(car.speed_kmh)]

func _notification(what: int) -> void:
    if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
        for action in ["steer_left", "steer_right", "throttle", "brake", "reset_car"]:
            Input.action_release(action)
    if what == NOTIFICATION_WM_GO_BACK_REQUEST:
        get_tree().quit()
