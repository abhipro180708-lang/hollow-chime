#version 120

varying vec4 vColor;

void main() {
    gl_FragData[0] = vec4(pow(max(vColor.rgb, vec3(0.0)), vec3(2.2)), vColor.a);
}
