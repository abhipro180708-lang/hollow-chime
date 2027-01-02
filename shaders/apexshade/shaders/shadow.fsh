#version 120

uniform sampler2D gtexture;

varying vec2 texCoord;
varying vec4 vColor;

void main() {
    vec4 col = texture2D(gtexture, texCoord) * vColor;
    if (col.a < 0.25) discard;
    gl_FragData[0] = col;
}
