shader_type spatial;
render_mode cull_disabled;

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform vec4 tint : source_color;
// CarFX sets this every physics tick for the tail, including on the road.
uniform float emission_energy = 0.35;

void fragment() {
	vec3 led = texture(albedo_texture, UV).rgb * tint.rgb;
	ALBEDO = led * 0.42;
	EMISSION = led * emission_energy;
	ROUGHNESS = 0.36;
}
