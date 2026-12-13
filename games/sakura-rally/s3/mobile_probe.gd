extends SceneTree
## Synthetic touch check on the actual standalone S3 scene, not an Android phone test.
func _initialize() -> void:
    _run.call_deferred()

func _touch(index: int, at: Vector2, down: bool) -> void:
    var ev := InputEventScreenTouch.new()
    ev.index = index
    ev.position = at
    ev.pressed = down
    root.push_input(ev, true)

func _run() -> void:
    var scene := (load("res://s3/mobile_main.tscn") as PackedScene).instantiate()
    root.add_child(scene)
    for i in 20:
        await process_frame
    if scene.buttons.size() != 5 or not is_instance_valid(scene.car):
        push_error("S3 TOUCH: scene or buttons not ready")
        quit(1)
        return
    var left: Vector2 = scene.buttons[0].position + Vector2(65, 45)
    var gas: Vector2 = scene.buttons[3].position + Vector2(65, 45)
    _touch(0, left, true)
    _touch(1, gas, true)
    await process_frame
    if not Input.is_action_pressed("steer_left") or not Input.is_action_pressed("throttle"):
        push_error("S3 TOUCH: simultaneous left and gas not received: left=%s gas=%s viewport=%s button=%s/%s" % [Input.is_action_pressed("steer_left"), Input.is_action_pressed("throttle"), root.get_visible_rect().size, left, gas])
        quit(1)
        return
    _touch(0, left, false)
    _touch(1, gas, false)
    await process_frame
    if Input.is_action_pressed("steer_left") or Input.is_action_pressed("throttle"):
        push_error("S3 TOUCH: actions stuck after release")
        quit(1)
        return
    print("S3 TOUCH: simultaneous steer and throttle press/release passed")
    scene.queue_free()
    await process_frame
    quit(0)
