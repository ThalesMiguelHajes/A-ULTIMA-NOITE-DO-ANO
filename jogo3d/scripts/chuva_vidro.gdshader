shader_type spatial;
// Gotas no vidro do carro. UV.x é o sorteio de cada gota; cada uma nasce, escorre e some.
render_mode unshaded, cull_disabled, shadows_disabled;

uniform float varrido = -1.0;          // segundos desde que o limpador passou; -1 = ele não chega aqui
uniform vec3 desce = vec3(0.0, -0.55, -0.83);
uniform float lento : hint_range(0.05, 1.0) = 0.22;
uniform vec4 cor : source_color = vec4(0.80, 0.88, 0.97, 0.55);
varying float vida;
varying float brilho;

void vertex() {
	float r = UV.x;
	vida = fract(TIME * lento * (0.6 + r) + r * 7.0);
	float solta = varrido < 0.0 ? pow(vida, 4.0) * 0.07 * step(0.45, fract(r * 13.0)) : 0.0;
	VERTEX += desce * solta;
	brilho = 0.55 + 0.45 * NORMAL.y;
}

void fragment() {
	float a = varrido < 0.0
		? smoothstep(0.0, 0.12, vida) * (1.0 - smoothstep(0.86, 1.0, vida))
		: smoothstep(UV.x * 1.1, UV.x * 1.1 + 0.08, varrido);
	ALBEDO = cor.rgb * brilho;
	ALPHA = cor.a * a;
}
