#version 120

varying vec2 texCoord;
varying vec4 vColor;
varying vec3 vViewPos;

void main() {
    vec4 pos = gl_ModelViewMatrix * gl_Vertex;
    vViewPos = pos.xyz;
    texCoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    vColor = gl_Color;
    gl_Position = gl_ProjectionMatrix * pos;
}
