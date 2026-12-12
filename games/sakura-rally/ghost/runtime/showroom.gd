extends VBoxContainer
## Ghost has one fixed finish. In its garage slot only, show inspection angles
## instead of offering paint chips that can't change the car. All thumbnails
## are rendered from the same model by the upstream thumbnail tool at build time.

const ThemeKit := preload("res://scripts/ui/ui_theme.gd")
const UIApi := preload("res://scripts/ui/ui_api.gd")
const InkButton := preload("res://scripts/ui/widgets/ink_button.gd")
const VIEWS := ["Orbit", "Front", "White", "Black", "Rear"]
const YAW: Array[float] = [32.0, 0.0, 72.0, -82.0, 180.0]
const HEIGHT: Array[float] = [2.8, 1.65, 1.5, 1.15, 1.85]

var buttons: Array[Button] = []
var selected := 0
var _angle := deg_to_rad(YAW[0])
var _height := HEIGHT[0]
var _orbit := _angle
var _panel: Control
var _livery: Control


func bind(panel: Control, livery: Control) -> void:
	_panel = panel
	_livery = livery
	add_to_group(&"ghost_views")
	add_theme_constant_override("separation", 14)
	add_child(ThemeKit.make_label("CAMERA", ThemeKit.tracked(ThemeKit.FONT_UI_BLACK, 4), 14, Color(ThemeKit.INK, 0.62)))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	var group := ButtonGroup.new()
	for i in VIEWS.size():
		var b := InkButton.new()
		b.custom_minimum_size = Vector2(100, 116)
		b.set_meta(&"no_focus_ring", true)
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = i == 0
		b.press_sound = &"toggle"
		b.pressed.connect(_select.bind(i))
		row.add_child(b)
		buttons.append(b)
		b.focus_neighbor_bottom = panel.car_selector.get_path()
		b.focus_neighbor_top = panel.back_button.get_path()
		for state: String in ["normal", "pressed", "hover", "hover_pressed"]:
			var on := state.ends_with("pressed")
			var sb := StyleBoxFlat.new()
			sb.set_corner_radius_all(14)
			sb.set_border_width_all(3 if on else 1)
			sb.border_color = ThemeKit.VERMILION if on else ThemeKit.INK_FAINT
			sb.bg_color = ThemeKit.SAKURA_PALE if on else ThemeKit.PAPER
			sb.shadow_color = Color(ThemeKit.INK, 0.16)
			sb.shadow_size = 9
			sb.shadow_offset = Vector2(0, 4)
			b.add_theme_stylebox_override(state, sb)
		var focus := StyleBoxFlat.new()
		focus.draw_center = false
		focus.set_corner_radius_all(16)
		focus.set_expand_margin_all(4.0)
		focus.set_border_width_all(2)
		focus.border_color = ThemeKit.SAKURA
		b.add_theme_stylebox_override("focus", focus)
		var thumb := TextureRect.new()
		thumb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		thumb.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		thumb.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		var path := "res://assets/ui/cars/ghost_test%s.png" % ("" if i == 0 else str(i))
		if ResourceLoader.exists(path):
			thumb.texture = load(path) as Texture2D
		thumb.position = Vector2(5, 10)
		thumb.size = Vector2(90, 58)
		b.add_child(thumb)
		var label := ThemeKit.make_label(VIEWS[i], ThemeKit.FONT_UI_BLACK, 19, ThemeKit.INK)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.position = Vector2(0, 71)
		label.size = Vector2(100, 30)
		b.add_child(label)
	UIApi.game().settings_changed.connect(_sync)
	_sync()


func _sync() -> void:
	visible = UIApi.setting("car_id") == "ghost_test"
	_livery.visible = not visible
	var target: Control = buttons[selected] if visible else _panel.livery_picker
	_panel.car_selector.focus_neighbor_top = target.get_path()
	_panel.back_button.focus_neighbor_bottom = target.get_path()


func _select(i: int) -> void:
	selected = i
	_orbit = _angle
	_sync()


## Override the parked Ghost shot only. The stock arc keeps the camera on +X,
## which hides the white half. Stay inside the workshop apron and adjust the lens
## for narrow screens rather than backing through a wall.
func frame(cam: CineCamera, delta: float) -> void:
	var smooth := 1.0 - exp(-delta * 5.0)
	if selected == 0:
		_orbit -= delta * 0.18
	var target := _orbit if selected == 0 else deg_to_rad(YAW[selected])
	_angle = lerp_angle(_angle, target, smooth)
	_height = lerpf(_height, HEIGHT[selected], smooth)
	var spot := cam.car.get_global_transform_interpolated()
	# Keep even the low lip and exhaust above the bottom car strip at 16:10.
	var pivot := spot.origin + Vector3.UP * (0.35 - 0.125 * _height)
	cam.global_position = cam._garage_pos(spot, _angle, 5.9, _height)
	cam.h_offset = 0.0
	cam.look_at(pivot, Vector3.UP)
	# Keep the split centred on the car even in a head-on view. Rotating the
	# lens, unlike h_offset, doesn't move the eye along the car's width.
	var aspect := cam.get_viewport().get_visible_rect().size.aspect()
	# In a three-quarter view the nearer bumper takes more horizontal space.
	var quarter := sin(2.0 * _angle)
	var half_w := lerpf(2.73, 4.51, absf(sin(_angle))) + 0.24 * absf(quarter)
	var tangent := maxf(half_w / aspect, 1.55 + _height * 0.20) / cam.global_position.distance_to(pivot)
	cam.fov = rad_to_deg(2.0 * atan(tangent))
	cam.rotate_object_local(Vector3.UP, atan((0.32 + 0.048 * quarter) * tangent * aspect))
