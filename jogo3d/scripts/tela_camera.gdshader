shader_type spatial;
// Tela de tubo com a imagem da câmera: linhas, chuvisco e um tremor de vez em quando.
render_mode unshaded, shadows_disabled, fog_disabled;
uniform sampler2D imagem : source_color, filter_linear;
uniform float ligada = 0.0;

float acaso(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 uv = UV;
	float t = floor(TIME * 14.0);
	uv.x += (acaso(vec2(floor(uv.y * 40.0), t)) - 0.5) * 0.02 * step(0.93, acaso(vec2(t, 3.0)));
	vec3 c = texture(imagem, uv).rgb;
	float l = dot(c, vec3(0.35, 0.5, 0.15)) * 1.5 + 0.04;
	l += (acaso(floor(UV * vec2(160.0, 120.0)) + t) - 0.5) * 0.16;
	l *= 0.85 + 0.15 * sin(UV.y * 380.0);
	ALBEDO = mix(vec3(0.012, 0.014, 0.016), l * vec3(0.72, 0.90, 1.0), ligada);
}
