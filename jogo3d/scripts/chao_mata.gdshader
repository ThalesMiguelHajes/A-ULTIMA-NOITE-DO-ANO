shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
// Chão da mata: grama e folha seca, terra batida onde se pisa, barro onde junta água.
// COLOR.r = tom, COLOR.g = quanto é terra, COLOR.b = quanto está molhado (ferramentas/blender/tri_chao.py).
uniform sampler2D grama : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D terra : source_color, filter_linear_mipmap, repeat_enable;

void fragment() {
	vec3 g = texture(grama, UV / 2.6).rgb * vec3(0.74, 0.66, 0.50);
	vec3 t = texture(terra, UV / 2.2).rgb;
	float grao = texture(terra, UV / 0.9).g;
	float k = smoothstep(0.30, 0.62, COLOR.g + (grao - 0.35) * 0.7);
	float poca = smoothstep(0.62, 0.95, COLOR.b + (0.4 - grao) * 0.6);
	ALBEDO = mix(g, t, k) * COLOR.r * mix(1.0, 0.52, COLOR.b);
	ROUGHNESS = mix(0.95, 0.22, poca * k);
	SPECULAR = mix(0.2, 0.6, poca * k);
}
