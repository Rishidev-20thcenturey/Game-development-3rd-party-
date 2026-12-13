shader_type spatial;
render_mode cull_disabled;

// The winter sky map has almost no contrast at the horizon. Keep the glTF
// base coat lit by the real scene, add a broad highlight from the sky edge
// in the clear finish. World-space, not screen-space, so it rolls over the
// panel normals as the car turns. No reflection probe, texture or extra pass.
uniform vec4 albedo : source_color;
uniform float metallic;
uniform float roughness;
uniform float coat;
uniform float coat_roughness;

void fragment() {
	vec3 n = normalize(NORMAL);
	vec3 reflected = mat3(INV_VIEW_MATRIX) * reflect(-VIEW, n);
	float edge = 1.0 - clamp(dot(VIEW, n), 0.0, 1.0);
	float sky = smoothstep(-0.035, 0.24, reflected.y) * (1.0 - smoothstep(0.28, 0.68, reflected.y));
	float glint = smoothstep(0.68, 0.97, reflected.y);
	ALBEDO = albedo.rgb;
	METALLIC = metallic;
	ROUGHNESS = roughness;
	CLEARCOAT = coat;
	CLEARCOAT_ROUGHNESS = coat_roughness;
	EMISSION = vec3(0.74, 0.88, 1.0) * (sky * 0.067 + glint * 0.035 + edge * edge * 0.05);
}
