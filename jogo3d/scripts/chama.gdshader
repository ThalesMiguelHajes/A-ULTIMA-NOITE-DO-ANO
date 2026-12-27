shader_type spatial;
// Chama da lareira: um quadro virado para quem olha, com línguas de fogo de ruído.
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;

void vertex() {
	mat4 v = VIEW_MATRIX * MODEL_MATRIX;
	vec3 x = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	vec3 centro = MODEL_MATRIX[3].xyz;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(centro + x * VERTEX.x + vec3(0.0, VERTEX.y, 0.0), 1.0)).xyz;
}

void fragment() {
	float y = 1.0 - UV.y;
	float fase = MODEL_MATRIX[3].x * 3.7;
	float n = texture(ruido, vec2(UV.x * 0.55 + fase, UV.y * 0.45 + TIME * 0.55)).r;
	float n2 = texture(ruido, vec2(UV.x * 1.3 - fase, UV.y * 0.8 + TIME * 0.95)).r;
	float x = abs(UV.x - 0.5 + (n - 0.5) * 0.35 * y) * 2.0;
	float corpo = (1.0 - smoothstep(0.35, 1.0, x + y * 0.55)) * (1.0 - y);
	float f = smoothstep(0.16, 0.62, corpo * (0.45 + n * 0.9 + n2 * 0.35));
	vec3 c = mix(vec3(0.75, 0.10, 0.01), vec3(1.0, 0.48, 0.10), smoothstep(0.15, 0.6, f));
	c = mix(c, vec3(1.0, 0.86, 0.45), smoothstep(0.65, 1.0, f));
	ALBEDO = c * f * smoothstep(0.0, 0.06, y);
}
