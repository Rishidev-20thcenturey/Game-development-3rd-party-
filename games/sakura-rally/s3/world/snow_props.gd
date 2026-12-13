extends RefCounted
## Merge all imported GLB pieces into one multi-surface mesh for MapWorld's
## existing chunked MultiMesh renderer. Never alters the source GLBs.
static func mesh_from_scene(scene: PackedScene) -> Mesh:
	var root := scene.instantiate()
	var combined := ArrayMesh.new()
	for item in root.find_children("*", "MeshInstance3D", true, false):
		var node := item as MeshInstance3D
		if node.mesh == null:
			continue
		var xf := Transform3D.IDENTITY
		var part: Node = node
		while part != root and part != null:
			if part is Node3D:
				xf = (part as Node3D).transform * xf
			part = part.get_parent()
		for surface in node.mesh.get_surface_count():
			var arrays := node.mesh.surface_get_arrays(surface)
			var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			for i in vertices.size():
				vertices[i] = xf * vertices[i]
			arrays[Mesh.ARRAY_VERTEX] = vertices
			if arrays[Mesh.ARRAY_NORMAL] != null:
				var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
				var normal_basis := xf.basis.inverse().transposed()
				for i in normals.size():
					normals[i] = (normal_basis * normals[i]).normalized()
				arrays[Mesh.ARRAY_NORMAL] = normals
			combined.add_surface_from_arrays(node.mesh.surface_get_primitive_type(surface), arrays)
			var mat := node.get_active_material(surface)
			if mat != null:
				if mat.resource_name.to_lower().contains("warm light") and mat is BaseMaterial3D:
					mat = mat.duplicate()
					mat.emission_enabled = true
					mat.emission = Color("ffbb6d")
					mat.emission_energy_multiplier = 0.7
				combined.surface_set_material(combined.get_surface_count() - 1, mat)
	root.free()
	return combined if combined.get_surface_count() > 0 else null
