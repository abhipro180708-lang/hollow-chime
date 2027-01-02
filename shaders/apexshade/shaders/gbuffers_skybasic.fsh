#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform mat4 gbufferModelViewInverse;
uniform vec3 sunPosition;
uniform float rainStrength;

varying vec4 vColor;
varying vec3 vViewPos;

void main() {
    vec3 worldDir = mat3(gbufferModelViewInverse) * (vViewPos / max(length(vViewPos), 1e-4));
    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));
    vec3 skyCol = computeSkyColor(worldDir, worldSun, rainStrength, GOLDEN_HOUR_STRENGTH);
    // Keep vanilla stars/sunset overlay subtly blended
    skyCol = mix(skyCol, skyCol + vColor.rgb * 0.25, vColor.a * 0.35);
    gl_FragData[0] = vec4(skyCol, 1.0);
}
