extends Node3D
## Ghost-only visual ground cues. No collider and no edits to the road or Car.
## The two paint shells alone leave holes in the shadow under the glass and
## grille. Use a closed, inset shadow silhouette instead of also drawing the
## cockpit, lights and 45k paint triangles in each directional shadow split.

# Fitted stations (metres): Z, shoulder half-width / height, roof half-width / height.
const SECTIONS := [
	[-1.96, 0.43, 0.50, 0.31, 0.60],
	[-1.65, 0.82, 0.58, 0.69, 0.72],
	[-0.71, 0.83, 0.73, 0.65, 0.85],
	[ 0.04, 0.84, 0.79, 0.56, 1.21],
	[ 0.78, 0.83, 0.81, 0.56, 1.20],
	[ 1.72, 0.85, 0.72, 0.63, 0.92],
	[ 2.11, 0.63, 0.64, 0.51, 0.79],
]
static var _hull: ArrayMesh
var _contact := MeshInstance3D.new()
var _car: Car


func _ready() -> void:
	_car = get_parent().get_parent() as Car
	if _hull == null:
		_hull = _build_hull()
	var proxy := MeshInstance3D.new()
	proxy.mesh = _hull
	proxy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(proxy)
	var ground := PlaneMesh.new()
	ground.size = Vector2(2.7, 5.2)
	var shade := ShaderMaterial.new()
	shade.shader = preload("res://ghost/contact.gdshader")
	ground.material = shade
	_contact.mesh = ground
	_contact.visible = false
	_contact.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_contact.visibility_range_end = 34.0
	add_child(_contact)


static func _build_hull() -> ArrayMesh:
	var points := PackedVector3Array()
	var indices := PackedInt32Array()
	for s: Array in SECTIONS:
		var base := points.size()
		for xy: Vector2 in [Vector2(-s[1], 0.26), Vector2(-s[1], s[2]), Vector2(-s[3], s[4]),
				Vector2(s[3], s[4]), Vector2(s[1], s[2]), Vector2(s[1], 0.26)]:
			points.append(Vector3(xy.x, xy.y, s[0]))
		if base > 0:
			for i in 6:
				var a := base + i
				var b := base + (i + 1) % 6
				indices.append_array([a, a - 6, b - 6, a, b - 6, b])
	var end := points.size() - 6
	for i in range(1, 5):
		indices.append_array([0, i + 1, i, end, end + i, end + i + 1])
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
	return mesh


func _physics_process(_delta: float) -> void:
	# One soft patch, angled to the four suspension offsets. Don't draw it
	# across an edge or under an airborne car. No extra raycasts.
	_contact.visible = _car.grounded_wheels == 4
	if not _contact.visible:
		return
	var w := _car.wheels
	var front: float = (w[0].offset_y + w[1].offset_y) * 0.5
	var rear: float = (w[2].offset_y + w[3].offset_y) * 0.5
	var roll: float = (w[1].offset_y + w[3].offset_y - w[0].offset_y - w[2].offset_y) * 0.5
	_contact.position.y = (front + rear) * 0.5 + 0.016
	_contact.rotation = Vector3(atan((front - rear) / Car.WHEELBASE), 0.0, atan(roll / (2.0 * Car.TRACK_HALF)))
