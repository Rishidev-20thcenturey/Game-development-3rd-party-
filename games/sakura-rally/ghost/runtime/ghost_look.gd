extends RefCounted
## Only the test scene uses this path. Never mutate a shared GLB material or the
## rally cars' cached ToonMaterials. Read from the mesh, not a previous override.

const FINISH := preload("res://ghost/finish.gdshader")
const RIM := preload("res://ghost/alloy.gdshader")
const LAMP := preload("res://ghost/lamp.gdshader")
const TYRE := "Meshesm8rim0011Mtl"
const CASTERS := ["Ghost Black", "Ghost White", TYRE]


static func apply(visuals: CarVisuals) -> Dictionary:
	var lights := {"head": [], "tail": []}
	var materials := {}
	for node in visuals.model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		# fit_model emits one surface per mesh, grouping body parts by material.
		var src := mi.mesh.surface_get_material(0) as BaseMaterial3D
		if not materials.has(src):
			materials[src] = _finish(src, lights)
		mi.set_surface_override_material(0, materials[src])
		# Keep the silhouette in the shadow maps, not the dashboard, lamp
		# interiors, calipers, window layers, badges or individual spokes.
		if src.resource_name not in CASTERS:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return lights


static func _finish(src: BaseMaterial3D, lights: Dictionary) -> Material:
	var key := src.resource_name
	if key in ["Ghost Black", "Ghost White"]:
		var paint := ShaderMaterial.new()
		paint.resource_name = key
		paint.shader = FINISH
		paint.set_shader_parameter("albedo", src.albedo_color)
		paint.set_shader_parameter("metallic", src.metallic)
		paint.set_shader_parameter("roughness", src.roughness)
		paint.set_shader_parameter("coat", src.clearcoat)
		paint.set_shader_parameter("coat_roughness", src.clearcoat_roughness)
		return paint
	if key in ["Meshesled111Mtl", "Meshesredlight1Mtl", "Meshesm8rim1Mtl"]:
		var m := ShaderMaterial.new()
		m.resource_name = key
		if key == "Meshesm8rim1Mtl":
			m.shader = RIM
		else:
			# The name containing "headlight" belongs to a smoked cover over
			# BOTH lamps. The front LEDs and rear red strip are underneath it.
			var tail := key == "Meshesredlight1Mtl"
			m.shader = LAMP
			m.set_shader_parameter("tint", Color("f22618") if tail else Color("eff7ff"))
			m.set_shader_parameter("emission_energy", 0.35 if tail else 0.7)
			lights["tail" if tail else "head"].append(m)
		if src.albedo_texture != null:
			m.set_shader_parameter("albedo_texture", src.albedo_texture)
		return m

	# Godot has already decoded the glTF factors to albedo_color. Keep its
	# texture bindings and sRGB conversions, including the two clearcoat paints.
	var base := src.duplicate() as BaseMaterial3D
	match key:
		TYRE:
			base.metallic_specular = 0.11
			base.roughness = 0.88
		"Meshespiggrill1Mtl", "Meshesff41Mtl", "Meshesblack151Mtl":
			base.metallic = 0.35
			base.roughness = 0.38
		"Meshesraidiator1Mtl":
			# This separate untextured backing is pure white in the upload.
			base.albedo_color = Color("101217")
			base.metallic_specular = 0.05
		"Mesheswindows1Mtl", "Meshesheadlight51Mtl":
			var window := key == "Mesheswindows1Mtl"
			base.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			base.albedo_color = Color("142030b0") if window else Color("080c143a")
			base.roughness = 0.15
			base.metallic_specular = 0.50 if window else 0.28
			base.render_priority = 2 if window else 1
		"Caliper1Mtl":
			base.metallic = 0.30
			base.roughness = 0.4
	return base
