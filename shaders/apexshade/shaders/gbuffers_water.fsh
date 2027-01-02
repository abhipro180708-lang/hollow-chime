#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D gtexture;
uniform mat4 gbufferModelViewInverse;
uniform vec3 sunPosition;
uniform vec3 cameraPosition;
uniform float frameTimeCounter;
uniform float rainStrength;

varying vec2 texCoord;
varying vec2 lmCoord;
varying vec4 vColor;
varying vec3 vNormal;
varying vec3 vWorldPos;
varying vec3 vViewPos;
varying float vIsWater;

void main() {
    vec4 tex = texture2D(gtexture, texCoord);
    vec4 col = tex * vColor;
    if (col.a < 0.04) discard;

    vec3 baseCol = pow(max(col.rgb, vec3(0.0)), vec3(2.2));
    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));
    float dayF, sunsetF, nightF;
    computeTimeFactors(worldSun, rainStrength, dayF, sunsetF, nightF);
    float skyLight = smoothstep(0.03, 0.97, lmCoord.y);

    if (vIsWater > 0.5) {
        vec2 wp = (vWorldPos + cameraPosition).xz;
        float e = 0.10;
        float h0 = waterWaves(wp, frameTimeCounter);
        float hx = waterWaves(wp + vec2(e, 0.0), frameTimeCounter);
        float hz = waterWaves(wp + vec2(0.0, e), frameTimeCounter);
        vec3 waveN = normalize(vec3((h0 - hx) * 1.15, 1.0, (h0 - hz) * 1.15));

        vec3 worldView = mat3(gbufferModelViewInverse) * (vViewPos / max(length(vViewPos), 1e-4));
        vec3 V = -worldView / max(length(worldView), 1e-4);

        // Crystal turquoise-emerald water base tinted softly by time of day
        vec3 waterTint = mix(vec3(0.03, 0.08, 0.14), vec3(0.06, 0.34, 0.44), dayF);
        waterTint = mix(waterTint, vec3(0.18, 0.24, 0.28), sunsetF * 0.45);
        vec3 finalCol = mix(baseCol * 0.65, waterTint, 0.58) * (0.25 + 0.75 * skyLight);

#if WATER_REFLECTIONS == 1
        vec3 reflDir = reflect(-V, waveN);
        reflDir.y = max(reflDir.y, 0.02);
        vec3 skyRefl = computeSkyColor(reflDir, worldSun, rainStrength, GOLDEN_HOUR_STRENGTH);
        float fresnel = clamp(0.06 + 0.88 * pow(1.0 - max(dot(waveN, V), 0.0), 4.0), 0.0, 0.92);
        finalCol = mix(finalCol, skyRefl, fresnel * 0.78 * skyLight);

        // Sparkling sun specular glint on ripples
        vec3 H = normalize(worldSun + V);
        float spec = pow(max(dot(waveN, H), 0.0), 110.0) * 2.8;
        vec3 glintCol = mix(vec3(1.0, 0.94, 0.82), vec3(1.05, 0.58, 0.24), sunsetF * 0.85);
        finalCol += glintCol * spec * skyLight * (1.0 - rainStrength * 0.85) * (1.0 - nightF * 0.85);
#endif
        float fTerm = pow(1.0 - max(dot(waveN, V), 0.0), 3.0);
        float alpha = clamp(mix(0.46, 0.84, 1.0 - WATER_CLARITY * 0.65) + fTerm * 0.25, 0.32, 0.90);
        gl_FragData[0] = vec4(finalCol, alpha);
    } else {
        // Stained glass, ice, slime, honey: crisp tinted translucency
        float blockLight = clamp((lmCoord.x - 0.03125) / 0.9375, 0.0, 1.0);
        float amb = 0.28 + 0.72 * skyLight + blockLight * 0.55;
        gl_FragData[0] = vec4(baseCol * amb, col.a);
    }
}
