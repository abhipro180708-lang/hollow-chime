#version 120
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D colortex0;
uniform sampler2D depthtex0;
uniform mat4 gbufferProjectionInverse;
uniform mat4 gbufferProjection;
uniform mat4 gbufferModelViewInverse;
uniform vec3 sunPosition;
uniform float far;
uniform float rainStrength;
uniform int isEyeInWater;
uniform vec3 fogColor;

varying vec2 texCoord;

vec3 reconstructViewPos(vec2 uv, float depth) {
    vec4 ndc = vec4(uv * 2.0 - 1.0, depth * 2.0 - 1.0, 1.0);
    vec4 view = gbufferProjectionInverse * ndc;
    return view.xyz / max(view.w, 1e-5);
}

void main() {
    vec3 color = texture2D(colortex0, texCoord).rgb;
    float depth = texture2D(depthtex0, texCoord).r;
    bool isSky = (depth >= 0.9999);

    vec3 viewPos = reconstructViewPos(texCoord, depth);
    float viewDist = length(viewPos);
    vec3 viewDir = viewPos / max(viewDist, 1e-4);
    vec3 worldDir = mat3(gbufferModelViewInverse) * viewDir;
    vec3 worldSun = mat3(gbufferModelViewInverse) * (sunPosition / max(length(sunPosition), 1e-4));

    float dayF, sunsetF, nightF;
    computeTimeFactors(worldSun, rainStrength, dayF, sunsetF, nightF);

    // 1. Atmospheric horizon / golden-hour / underwater fog
#if FOG_ENABLED == 1
    if (!isSky) {
        float fogRange = max(far * 0.95, 48.0);
        float fogFactor = 1.0 - exp(-pow(viewDist / fogRange, 1.65) * 1.45 * FOG_DENSITY);
        fogFactor = clamp(fogFactor, 0.0, 0.90);
        vec3 atmFog = computeSkyColor(worldDir, worldSun, rainStrength, GOLDEN_HOUR_STRENGTH);
        if (isEyeInWater == 1) {
            atmFog = vec3(0.025, 0.20, 0.28);
            fogFactor = 1.0 - exp(-viewDist * 0.065);
        } else if (isEyeInWater == 2) {
            atmFog = vec3(0.95, 0.26, 0.04);
            fogFactor = 1.0 - exp(-viewDist * 0.35);
        }
        color = mix(color, atmFog, fogFactor);
    }
#endif

    // Subtle underwater crystal aqua tint even on close blocks
    if (isEyeInWater == 1) {
        color *= vec3(0.68, 0.96, 1.05);
    }

    // 2. Lightweight volumetric golden sun rays (10 taps — super potato-PC friendly!)
#if GOD_RAYS == 1
    vec3 sunViewNorm = sunPosition / max(length(sunPosition), 1e-4);
    if (sunViewNorm.z < 0.05 && isEyeInWater == 0 && rainStrength < 0.85 && nightF < 0.85) {
        vec4 sunClip = gbufferProjection * vec4(sunPosition, 1.0);
        if (sunClip.w > 0.001) {
            vec2 sunUv = (sunClip.xy / sunClip.w) * 0.5 + 0.5;
            if (sunUv.x > -0.35 && sunUv.x < 1.35 && sunUv.y > -0.35 && sunUv.y < 1.35) {
                vec2 delta = (texCoord - sunUv) * (0.85 / 10.0);
                vec2 rayUv = texCoord;
                float raySum = 0.0;
                float decay = 1.0;
                for (int i = 0; i < 10; i++) {
                    rayUv -= delta;
                    if (rayUv.x >= 0.0 && rayUv.x <= 1.0 && rayUv.y >= 0.0 && rayUv.y <= 1.0) {
                        float dSample = texture2D(depthtex0, rayUv).r;
                        raySum += step(0.9995, dSample) * decay;
                    }
                    decay *= 0.88;
                }
                float lookDot = max(dot(viewDir, sunViewNorm), 0.0);
                float facing = pow(lookDot, 3.0);
                vec3 rayCol = mix(vec3(1.05, 0.92, 0.68), vec3(1.20, 0.60, 0.24), sunsetF * 0.85);
                color += rayCol * (raySum / 10.0) * facing * GOD_RAY_STRENGTH * (0.35 + 0.65 * GOLDEN_HOUR_STRENGTH) * (1.0 - rainStrength) * (1.0 - nightF);
            }
        }
    }
#endif

    // 3. Soft potato-PC friendly golden/emissive bloom (8-tap rotated ring)
#if BLOOM_ENABLED == 1
    vec3 bloom = vec3(0.0);
    float r1 = 0.0045;
    float r2 = 0.0110;
    vec2 offs[8];
    offs[0] = vec2( r1,  0.0);
    offs[1] = vec2(-r1,  0.0);
    offs[2] = vec2( 0.0,  r1);
    offs[3] = vec2( 0.0, -r1);
    offs[4] = vec2( r2,  r2) * 0.707;
    offs[5] = vec2(-r2,  r2) * 0.707;
    offs[6] = vec2( r2, -r2) * 0.707;
    offs[7] = vec2(-r2, -r2) * 0.707;
    for (int i = 0; i < 8; i++) {
        vec3 s = texture2D(colortex0, clamp(texCoord + offs[i], 0.0, 1.0)).rgb;
        float br = max(safeLuma(s) - 0.78, 0.0);
        bloom += s * br;
    }
    bloom *= (1.0 / 8.0);
    color += bloom * BLOOM_STRENGTH * 0.75;
#endif

    // 4. Exposure + ACES Filmic (or soft Reinhard) Tone Mapping
    color *= EXPOSURE;
#if TONEMAP_MODE == 0
    color = acesToneMap(color);
#else
    color = color / (color + vec3(1.0));
#endif

    // Linear -> sRGB gamma
    color = pow(max(color, vec3(0.0)), vec3(1.0 / 2.2));

    // 5. Crisp natural vibrance
    color = applyVibrance(color, VIBRANCE);

    // 6. Subtle cinema vignette + anti-banding dither
#if VIGNETTE_ENABLED == 1
    vec2 vc = texCoord - 0.5;
    float vig = 1.0 - dot(vc, vc) * 0.52;
    color *= clamp(vig, 0.72, 1.0);
#endif
    float dither = (hash12(gl_FragCoord.xy) - 0.5) * (1.0 / 255.0);
    color = clamp(color + vec3(dither), 0.0, 1.0);

    gl_FragData[0] = vec4(color, 1.0);
}
