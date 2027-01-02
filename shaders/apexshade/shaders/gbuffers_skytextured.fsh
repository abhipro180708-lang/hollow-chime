#version 120

uniform sampler2D gtexture;

varying vec2 texCoord;
varying vec4 vColor;

void main() {
    vec4 col = texture2D(gtexture, texCoord) * vColor;
    if (col.a < 0.05) discard;
    // Soft warm glow on sun/moon sprites
    vec3 lin = pow(max(col.rgb, vec3(0.0)), vec3(2.2));
    gl_FragData[0] = vec4(lin * 1.45, col.a * 0.88);
}
