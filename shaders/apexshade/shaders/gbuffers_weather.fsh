#version 120

uniform sampler2D gtexture;

varying vec2 texCoord;
varying vec4 vColor;

void main() {
    vec4 col = texture2D(gtexture, texCoord) * vColor;
    if (col.a < 0.05) discard;
    vec3 lin = pow(max(col.rgb, vec3(0.0)), vec3(2.2));
    gl_FragData[0] = vec4(lin * vec3(0.76, 0.84, 0.96), col.a * 0.52);
}
