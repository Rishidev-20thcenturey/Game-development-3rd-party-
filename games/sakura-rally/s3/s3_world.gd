extends Node3D
## Separate S3 development world. No changes to the two shipped stages.
## All placement is deterministic. This is not yet connected to campaign or stage select.

const DATA := preload("res://s3/route.json")
const ROOT := "res://s3/assets/"
var path: Array[Vector3] = []
var mats := {}
var surface: StaticBody3D

func _ready() -> void:
    for v in DATA.data.points:
        path.append(Vector3(v[0], v[1], v[2]))
    _lighting()
    _materials()
    surface = StaticBody3D.new()
    surface.name = "S3Surface"
    surface.collision_layer = 1
    surface.set_meta("surface", &"tarmac")
    add_child(surface)
    _terrain()
    _road()
    _dress()
    print("S3: world built; %d samples" % path.size())

func _lighting() -> void:
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_COLOR
    env.environment.background_color = Color("36445f")
    env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.environment.ambient_light_color = Color("a3b7d4")
    env.environment.ambient_light_energy = 0.52
    env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    env.environment.fog_enabled = true
    env.environment.fog_light_color = Color("8292a7")
    env.environment.fog_density = 0.0011
    add_child(env)
    var sun := DirectionalLight3D.new()
    sun.name = "TwilightLight"
    sun.light_color = Color("9db4d5")
    sun.light_energy = 0.42
    sun.rotation_degrees = Vector3(-22, -35, 0)
    sun.shadow_enabled = true
    add_child(sun)

func _mat(color: Color, roughness := 1.0) -> StandardMaterial3D:
    var m := StandardMaterial3D.new()
    m.albedo_color = color
    m.roughness = roughness
    return m

func _materials() -> void:
    mats.snow = _mat(Color("93a5b7"))
    mats.road = _mat(Color("3d4a58"))
    mats.verge = _mat(Color("b0bfca"))
    mats.stripe = _mat(Color("c0cad0"))

func _mesh(verts: PackedVector3Array, idx: PackedInt32Array, material: Material, collision := false) -> void:
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = verts
    arrays[Mesh.ARRAY_INDEX] = idx
    # Flat-up normals intentionally keep the first terrain pass soft, including slopes.
    var normals := PackedVector3Array()
    normals.resize(verts.size())
    normals.fill(Vector3.UP)
    arrays[Mesh.ARRAY_NORMAL] = normals
    var mesh := ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
    var vis := MeshInstance3D.new()
    vis.mesh = mesh
    vis.material_override = material
    add_child(vis)
    if collision:
        var shape := CollisionShape3D.new()
        shape.shape = mesh.create_trimesh_shape()
        surface.add_child(shape)

func _height(x: float, z: float) -> float:
    var best := INF
    var h := 0.0
    for p in path:
        var d := Vector2(x - p.x, z - p.z).length_squared()
        if d < best:
            best = d
            h = p.y
    var distance := sqrt(best)
    var mountain := sin(x * 0.006) * cos(z * 0.005) * 18.0 + sin((x + z) * 0.012) * 7.0
    return h - 0.35 + mountain * smoothstep(18.0, 120.0, distance)

func _terrain() -> void:
    # Coarse connected terrain under the full open stage. Later replace with the game's
    # chunked terrain/LOD system; this first pass is not a final mobile performance budget.
    const STEP := 20.0
    const NX := 81
    const NZ := 91
    var v := PackedVector3Array()
    var idx := PackedInt32Array()
    for iz in NZ:
        for ix in NX:
            var x := -950.0 + ix * STEP
            var z := -1050.0 + iz * STEP
            v.append(Vector3(x, _height(x, z), z))
    for iz in NZ - 1:
        for ix in NX - 1:
            var a := iz * NX + ix
            # Keep a channel for the road so the coarse terrain cannot cover it.
            var center := (v[a] + v[a + NX + 1]) * 0.5
            var d := INF
            for p in path:
                d = minf(d, Vector2(center.x - p.x, center.z - p.z).length())
            if d > 9.5:
                idx.append_array(PackedInt32Array([a, a + 1, a + NX, a + 1, a + NX + 1, a + NX]))
    _mesh(v, idx, mats.snow, true)

func _strip(from: float, to: float, elevation: float, material: Material, collision := false) -> void:
    var v := PackedVector3Array()
    var idx := PackedInt32Array()
    for i in path.size():
        var p := path[i]
        var tangent := (path[mini(i + 1, path.size() - 1)] - path[maxi(i - 1, 0)]).normalized()
        var side := Vector3(-tangent.z, 0.0, tangent.x).normalized()
        v.append(p + side * from + Vector3.UP * elevation)
        v.append(p + side * to + Vector3.UP * elevation)
    for i in path.size() - 1:
        var a := i * 2
        idx.append_array(PackedInt32Array([a, a + 2, a + 1, a + 1, a + 2, a + 3]))
    _mesh(v, idx, material, collision)

func _road() -> void:
    _strip(-24.0, 24.0, -0.12, mats.snow, true)
    _strip(-6.6, 6.6, 0.04, mats.verge)
    _strip(-5.0, 5.0, 0.08, mats.road, true)
    # Narrow pale edge lines aid visibility without a bright white road.
    _strip(-4.65, -4.52, 0.09, mats.stripe)
    _strip(4.52, 4.65, 0.09, mats.stripe)

func _place(name: String, p: Vector3, yaw: float, factor := 1.0) -> Node3D:
    var scene := load(ROOT + name + ".glb") as PackedScene
    if scene == null:
        push_error("S3: missing prop " + name)
        return null
    var prop := scene.instantiate() as Node3D
    prop.position = p
    prop.rotation.y = yaw
    prop.scale = Vector3.ONE * factor
    add_child(prop)
    if name == "stone_lantern":
        _lantern_glow(prop)
    return prop

func _lantern_glow(prop: Node3D) -> void:
    # Limit real lights to the village lantern; repeated distant lanterns should use
    # emissive materials only when S3 gets a proper mobile lighting budget.
    var nodes: Array[Node] = [prop]
    while not nodes.is_empty():
        var node: Node = nodes.pop_back()
        nodes.append_array(node.get_children())
        if node is MeshInstance3D:
            var mesh_node := node as MeshInstance3D
            if mesh_node.mesh == null:
                continue
            for i in mesh_node.mesh.get_surface_count():
                var original := mesh_node.mesh.surface_get_material(i)
                if original is StandardMaterial3D and "warm light opening" in original.resource_name.to_lower():
                    var glow := original.duplicate() as StandardMaterial3D
                    glow.emission_enabled = true
                    glow.emission = Color("ffc57e")
                    glow.emission_energy_multiplier = 0.7
                    mesh_node.set_surface_override_material(i, glow)
    var light := OmniLight3D.new()
    light.position = Vector3(0, 1.1, 0)
    light.light_color = Color("ffbd75")
    light.light_energy = 0.55
    light.omni_range = 5.0
    light.shadow_enabled = false
    prop.add_child(light)

func _dress() -> void:
    var rng := RandomNumberGenerator.new()
    rng.seed = 309012
    # Sparse reusable trees, outside the driving surface. A final dressing pass must
    # still check every placement against both sides of nearby switchbacks.
    for i in range(5, path.size() - 5, 5):
        var tangent := (path[i + 1] - path[i - 1]).normalized()
        var side := Vector3(-tangent.z, 0, tangent.x).normalized()
        for sign_ in [-1.0, 1.0]:
            var candidate: Vector3 = path[i] + side * sign_ * rng.randf_range(19.0, 32.0)
            var nearest := INF
            for other in path:
                nearest = minf(nearest, Vector2(candidate.x - other.x, candidate.z - other.z).length())
            if nearest < 11.0:
                continue
            candidate.y = _height(candidate.x, candidate.z)
            _place("pine_tall" if rng.randf() > 0.5 else "pine_broad", candidate, rng.randf_range(-PI, PI), rng.randf_range(1.2, 1.8))
    var start := path[3]
    var heading := (path[5] - path[2]).normalized()
    var side := Vector3(-heading.z, 0, heading.x).normalized()
    for spec in [["mountain_house", 22.0, 0.0, 1.25], ["snowman", 14.0, 9.0, 0.45], ["stone_lantern", 11.5, -4.0, 1.0], ["wooden_signboard", -12.0, 5.0, 1.0]]:
        var p: Vector3 = start + side * spec[1] + heading * spec[2]
        p.y = _height(p.x, p.z)
        _place(spec[0], p, atan2(heading.x, heading.z), spec[3])
