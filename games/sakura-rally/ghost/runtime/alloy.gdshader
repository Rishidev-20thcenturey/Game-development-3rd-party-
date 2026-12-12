shader_type spatial;
render_mode cull_disabled;

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap, repeat_enable;
varying float polished;

void vertex() {
	// Mill only outward-facing spoke and lip surfaces. The recessed brake
	// disc and hub share this atlas and should not be brightened with them.
	polished = smoothstep(0.38, 0.88, abs(NORMAL.x))
		* smoothstep(0.047, 0.086, abs(VERTEX.x))
		* smoothstep(0.04, 0.06, length(VERTEX.yz));
}

void fragment() {
	vec3 alloy = texture(albedo_texture, UV).rgb;
	ALBEDO = mix(alloy, vec3(0.48, 0.52, 0.58), 0.69 * polished);
	METALLIC = 0.34 + 0.42 * polished;
	ROUGHNESS = 0.45 - 0.21 * polished;
}
