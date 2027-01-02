#version 120
// The End mystic violet void dome
varying vec3 vViewPos;

void main() {
    vec3 dir = vViewPos / max(length(vViewPos), 1e-4);
    float horiz = pow(1.0 - abs(dir.y), 2.6);
    vec3 endCol = mix(vec3(0.012, 0.008, 0.025), vec3(0.11, 0.045, 0.18), horiz);
    gl_FragData[0] = vec4(endCol, 1.0);
}
