#version 120

varying vec4 vColor;
varying vec3 vViewPos;

void main() {
    vec4 pos = gl_ModelViewMatrix * gl_Vertex;
    vViewPos = pos.xyz;
    vColor = gl_Color;
    gl_Position = gl_ProjectionMatrix * pos;
}
