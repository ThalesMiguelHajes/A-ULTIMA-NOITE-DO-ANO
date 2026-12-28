shader_type spatial;
render_mode specular_schlick_ggx, cull_disabled;
// Água parada: escura, com ondinha e pingo de chuva. "casa" acende na água as janelas da pousada.
uniform sampler2D ondas : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 ceu : source_color = vec3(0.2, 0.24, 0.3);
uniform float chuva = 1.0;
uniform float casa = 0.0;
uniform vec2 onde = vec2(-55.5, -6.6);
varying vec3 mundo_p;

float sorte(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

// um anel que nasce, abre e some, um por quadrado de 40 cm
float pingo(vec2 p, float t) {
	vec2 q = floor(p);
	float s = sorte(q);
	float f = fract(t * (0.7 + s * 0.5) + s * 7.0);
	vec2 c = vec2(sorte(q + 3.1), sorte(q + 9.7)) * 0.5 + 0.25;
	float d = length(fract(p) - c);
	return smoothstep(0.05, 0.0, abs(d - f * 0.34)) * (1.0 - f);
}

void vertex() { mundo_p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = mundo_p.xz;
	vec3 a = texture(ondas, p * 0.21 + vec2(TIME * 0.011, TIME * 0.007)).xyz * 2.0 - 1.0;
	vec3 b = texture(ondas, p * 0.53 - vec2(TIME * 0.013, -TIME * 0.009)).xyz * 2.0 - 1.0;
	vec2 onda = (a.xy + b.xy) * 0.16;
	float anel = (pingo(p * 2.5, TIME) + pingo(p * 2.5 + 0.47, TIME * 1.13 + 3.0)) * chuva * smoothstep(16.0, 5.0, -VERTEX.z);
	vec3 n = normalize(vec3(onda.x + anel * 0.25, 1.0, onda.y));
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	float raso = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 4.0);
	vec3 cor = ceu * (0.10 + 0.75 * raso) + ceu * anel * 0.35;
	// a fachada de cabeça para baixo: cinco janelas compridas, tremidas pela onda
	vec2 q = p - onde + onda * 1.9;
	float luz = 0.0;
	for (int i = 0; i < 5; i++) {
		vec2 c = vec2(float(i) * 1.05 - 2.1, float(i % 2) * 0.22);
		vec2 d = abs(vec2(q.x - c.x, q.y - c.y));
		luz += smoothstep(0.24, 0.12, d.x) * smoothstep(0.95, 0.35, d.y);
	}
	luz *= 0.65 + 0.35 * sin(q.y * 26.0 + TIME * 1.7 + q.x * 3.0);
	ALBEDO = vec3(0.012, 0.016, 0.017);
	EMISSION = cor + vec3(1.0, 0.56, 0.20) * luz * casa * 0.9;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz) * (FRONT_FACING ? 1.0 : -1.0);
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
}
