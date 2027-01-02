#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D gtexture;
uniform vec3 sunPosition;
uniform mat4 gbufferModelViewInverse;
uniform float rainStrength;

varying vec2 texCoord;
varying vec2 lmCoord;
varying vec4 vColor;
varying vec3 vNormal;

void main() {
    vec4 col = texture2D(gtexture, texCoord) * vColor;
    if (col.a < 0.08) discard;
    vec3 baseCol = pow(max(col.rgb, vec3(0.0)), vec3(2.2));
    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));
    float dayF, sunsetF, nightF;
    computeTimeFactors(worldSun, rainStrength, dayF, sunsetF, nightF);

    float skyLight = smoothstep(0.03, 0.97, lmCoord.y);
    float blockLight = clamp((lmCoord.x - 0.03125) / 0.9375, 0.0, 1.0);
    vec3 warm = mix(vec3(0.95, 0.97, 1.04), vec3(1.18, 0.86, 0.56), sunsetF * 0.65);
    vec3 lit = baseCol * (warm * (0.28 + 0.72 * skyLight) + vec3(1.25, 0.76, 0.36) * pow(blockLight, 1.7) * TORCH_WARMTH + vec3(0.08));
    gl_FragData[0] = vec4(lit, col.a);
}
