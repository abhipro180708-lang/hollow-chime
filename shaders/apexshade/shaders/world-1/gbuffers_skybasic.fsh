#version 120
// Nether warm ember dome — prevents Overworld blue sky inside world-1
uniform vec3 fogColor;
varying vec3 vViewPos;

void main() {
    vec3 dir = vViewPos / max(length(vViewPos), 1e-4);
    float horiz = pow(1.0 - abs(dir.y), 2.2);
    vec3 baseFog = pow(max(fogColor, vec3(0.08, 0.015, 0.01)), vec3(2.2));
    vec3 ember = vec3(0.45, 0.10, 0.03) * horiz + baseFog * 0.85;
    gl_FragData[0] = vec4(ember, 1.0);
}
