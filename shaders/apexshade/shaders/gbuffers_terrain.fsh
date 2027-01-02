#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D gtexture;
uniform sampler2D shadowtex0;
uniform mat4 gbufferModelViewInverse;
uniform vec3 sunPosition;
uniform vec3 moonPosition;
uniform float frameTimeCounter;
uniform float rainStrength;

varying vec2 texCoord;
varying vec2 lmCoord;
varying vec4 vColor;
varying vec3 vNormal;
varying vec3 vWorldPos;
varying vec4 vShadowPos;
varying float vIsEmissive;
varying float vIsFoliage;

void main() {
    vec4 tex = texture2D(gtexture, texCoord);
    vec4 albedo = tex * vColor;
    if (albedo.a < 0.12) discard;

    // Work in approximate linear space for rich filmic lighting
    vec3 baseCol = pow(max(albedo.rgb, vec3(0.0)), vec3(2.2));
    vec3 viewN = vNormal / max(length(vNormal), 1e-4);
    vec3 worldN = mat3(gbufferModelViewInverse) * viewN;
    worldN = worldN / max(length(worldN), 1e-4);

    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));
    vec3 worldMoon = mat3(gbufferModelViewInverse) * (moonPosition / max(length(moonPosition), 1e-4));
    float dayF, sunsetF, nightF;
    computeTimeFactors(worldSun, rainStrength, dayF, sunsetF, nightF);

    float skyLight = smoothstep(0.03, 0.97, lmCoord.y);
    float blockLight = clamp((lmCoord.x - 0.03125) / 0.9375, 0.0, 1.0);

    // Sun / moon directional light with soft foliage subsurface wrap
    vec3 lightDir = (nightF > 0.55) ? worldMoon : worldSun;
    float ndl = dot(worldN, lightDir);
    if (vIsFoliage > 0.5) {
        ndl = clamp(ndl * 0.45 + 0.55, 0.25, 1.0);
    } else {
        ndl = max(ndl, 0.0);
    }

    float shadow = 1.0;
#if SHADOW_QUALITY >= 1
    if (skyLight > 0.05 && ndl > 0.02) {
        float bias = 0.0018 + (1.0 - ndl) * 0.0032;
        if (vIsFoliage > 0.5) bias = 0.0035;
        shadow = sampleSoftShadow(shadowtex0, vShadowPos, bias, float(shadowMapResolution));
    }
#endif

    // Sun & golden-hour color palette
    vec3 sunCol = mix(vec3(1.18, 1.08, 0.92), vec3(1.52, 0.72, 0.30), sunsetF * clamp(GOLDEN_HOUR_STRENGTH, 0.4, 1.4));
    sunCol = mix(sunCol, vec3(0.55, 0.60, 0.68), rainStrength * 0.75);
    vec3 moonCol = vec3(0.24, 0.34, 0.58);
    vec3 directCol = mix(sunCol, moonCol, nightF * 0.92);

    // Crisp cool skylight ambient + warm bounced ground fill
    float hemi = worldN.y * 0.5 + 0.5;
    vec3 skyAmb = mix(vec3(0.07, 0.10, 0.18), vec3(0.32, 0.44, 0.66), dayF);
    skyAmb = mix(skyAmb, vec3(0.42, 0.28, 0.22), sunsetF * 0.55);
    vec3 groundAmb = skyAmb * vec3(0.68, 0.60, 0.52);
    vec3 ambient = mix(groundAmb, skyAmb, hemi) * (0.18 + 0.82 * skyLight);

    // Minimum readable cave light so caves never turn pitch black
    ambient += vec3(0.045, 0.050, 0.068);

    // Warm flickering colored torchlight
    vec3 torchCol = vec3(0.0);
#if COLORED_TORCHLIGHT == 1
    float flicker = 0.95 + 0.05 * sin(frameTimeCounter * 4.3 + vWorldPos.x * 0.9 + vWorldPos.z * 0.7);
    float torchFalloff = pow(blockLight, 1.75) * 1.45 * TORCH_WARMTH * flicker;
    torchCol = mix(vec3(1.25, 0.52, 0.16), vec3(1.35, 0.86, 0.42), blockLight) * torchFalloff;
#else
    torchCol = vec3(pow(blockLight, 1.9) * 1.05);
#endif

    // Subtle sunlight boost + emissive self-glow for lava/lanterns/sea lanterns
    vec3 direct = directCol * ndl * shadow * skyLight * (0.78 + 0.22 * (1.0 - rainStrength));
    vec3 lit = baseCol * (ambient + direct + torchCol);

    if (vIsEmissive > 0.5) {
        lit = max(lit, baseCol * (1.28 * EMISSIVE_BOOST));
    }

    gl_FragData[0] = vec4(lit, albedo.a);
}
