shader_type canvas_item;
// M0-07 C 层整体调色（对照 ART-001 §8.3 的 shd_c_layer_grade）
// 职责：把 C 层死死压在 G11 上限之下 —— 饱和归零、墨阶量化、亮度 ≤ 纸白 60%、墨幕联动。
// 纪律：本 shader 只降不升（不产生任何自发光、不引入色相）。

// G11：C 层灰度最亮像素不得亮过 A 层纸白描边的 60%（ART 标〔待验证〕，M0 实测取 0.60）
uniform float brightness_cap : hint_range(0.0, 1.0) = 0.60;
// 纸白 luma（A 层描边基准，与 ui 层 PAPER 同源：0.93 / 0.90 / 0.84）
uniform float paper_luma : hint_range(0.0, 1.0) = 0.906;
// 饱和上限（≈0：C 层不携带高饱和色相）
uniform float sat_cap : hint_range(0.0, 1.0) = 0.02;
// 墨阶分面（ART §7.4.2：4–5 阶）
uniform float ink_levels : hint_range(2.0, 8.0) = 5.0;
// G5 墨幕：密集时再压暗 20–30%（0 = 不压）
uniform float density_darken : hint_range(0.0, 0.5) = 0.0;
// 暗角（占位观感，不影响上限）
uniform float vignette : hint_range(0.0, 0.9) = 0.12;

void fragment() {
	vec4 tex = texture(TEXTURE, UV);
	vec3 c = tex.rgb;
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	// 1) 饱和归零（保留 sat_cap 的极小残余，避免死灰断层）
	c = mix(vec3(l), c, clamp(sat_cap, 0.0, 1.0));
	// 2) 墨阶量化（4–5 阶分面）
	float steps = max(ink_levels, 2.0);
	c = floor(c * steps + 0.5) / steps;
	// 3) 亮度上限：换算成「相对纸白的比例」
	float cap = clamp(brightness_cap, 0.0, 1.0) * paper_luma;
	float l2 = dot(c, vec3(0.2126, 0.7152, 0.0722));
	if (l2 > cap) {
		c *= cap / max(l2, 0.0001);
	}
	// 4) 墨幕联动（G5 / G11）
	c *= (1.0 - clamp(density_darken, 0.0, 0.5));
	// 5) 暗角
	vec2 d = UV - vec2(0.5);
	float r = length(d) * 1.41421356;
	c *= (1.0 - clamp(vignette, 0.0, 0.9) * smoothstep(0.55, 1.0, r));
	COLOR = vec4(c, tex.a);
}
