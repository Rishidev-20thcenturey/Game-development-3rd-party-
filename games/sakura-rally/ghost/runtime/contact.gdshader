shader_type spatial;
render_mode unshaded, depth_draw_never, cull_back;

varying vec2 ground;

void vertex() {
	ground = VERTEX.xz;
}

void fragment() {
	// A rounded footprint, tighter and darker at each tyre contact patch.
	vec2 d = abs(ground - vec2(0.0, 0.09)) - vec2(0.55, 1.77);
	float body = 1.0 - smoothstep(0.0, 0.73, length(max(d, vec2(0.0))));
	vec2 tyre = (abs(ground) - vec2(0.78, 1.275)) * vec2(2.5, 3.2);
	float tread = 1.0 - smoothstep(0.10, 1.0, dot(tyre, tyre));
	ALBEDO = vec3(0.006, 0.009, 0.018);
	ALPHA = max(0.72 * body, 0.88 * tread);
}
