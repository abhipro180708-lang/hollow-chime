#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D gtexture;
uniform mat4 gbufferModelViewInverse;
uniform vec3 sunPosition;
uniform float rainStrength;

varying vec2 texCoord;
varying vec4 vColor;
varying vec3 vViewPos;

void main() {
    vec4 col = texture2D(gtexture, texCoord) * vColor;
    if (col.a < 0.05) discard;

    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));
    vec3 worldDir = mat3(gbufferModelViewInverse) * (vViewPos / max(length(vViewPos), 1e-4));
    float dayF, sunsetF, nightF;
    computeTimeFactors(worldSun, rainStrength, dayF, sunsetF, nightF);

    float sunRim = pow(max(dot(worldDir, worldSun), 0.0), 6.0);
    vec3 cloudTint = mix(vec3(0.24, 0.30, 0.44), vec3(1.06, 1.00, 0.94), dayF);
    cloudTint = mix(cloudTint, vec3(1.22, 0.72, 0.42), sunsetF * 0.78);
    cloudTint = mix(cloudTint, vec3(0.55, 0.60, 0.68), rainStrength * 0.65);
    col.rgb = pow(max(col.rgb, vec3(0.0)), vec3(2.2));
    col.rgb *= cloudTint;
    col.rgb += vec3(1.10, 0.72, 0.36) * sunRim * 0.42 * (1.0 - nightF * 0.85) * (1.0 - rainStrength * 0.8);

    float distFade = 1.0 - smoothstep(140.0, 320.0, length(vViewPos));
    gl_FragData[0] = vec4(col.rgb, col.a * distFade * 0.88);
}
