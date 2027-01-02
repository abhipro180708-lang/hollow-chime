#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D gtexture;
uniform vec4 entityColor;
uniform vec3 sunPosition;
uniform mat4 gbufferModelViewInverse;
uniform float rainStrength;

varying vec2 texCoord;
varying vec2 lmCoord;
varying vec4 vColor;
varying vec3 vNormal;

void main() {
    vec4 col = texture2D(gtexture, texCoord) * vColor;
    if (col.a < 0.10) discard;

    // Preserve damage hit-flash cleanly
    col.rgb = mix(col.rgb, entityColor.rgb, entityColor.a);

    vec3 baseCol = pow(max(col.rgb, vec3(0.0)), vec3(2.2));
    vec3 worldN = mat3(gbufferModelViewInverse) * (vNormal / max(length(vNormal), 1e-4));
    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));
    float dayF, sunsetF, nightF;
    computeTimeFactors(worldSun, rainStrength, dayF, sunsetF, nightF);

    float skyLight = smoothstep(0.03, 0.97, lmCoord.y);
    float blockLight = clamp((lmCoord.x - 0.03125) / 0.9375, 0.0, 1.0);
    float ndl = max(dot(worldN / max(length(worldN), 1e-4), worldSun), 0.0) * (1.0 - nightF * 0.75);

    vec3 sunTint = mix(vec3(1.10, 1.02, 0.92), vec3(1.38, 0.78, 0.42), sunsetF * 0.8);
    vec3 amb = mix(vec3(0.14, 0.17, 0.25), vec3(0.50, 0.56, 0.66), dayF) * (0.28 + 0.72 * skyLight) + vec3(0.06);
    vec3 torch = vec3(1.25, 0.72, 0.34) * pow(blockLight, 1.75) * TORCH_WARMTH;

    vec3 lit = baseCol * (amb + sunTint * ndl * skyLight * 0.68 + torch);
    gl_FragData[0] = vec4(lit, col.a);
}
