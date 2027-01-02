// ==============================================================================
// ApexShade v1.0.0 — Shared Math, Golden-Hour Sky & Filmic Color Helpers
// 100% Original Code by Apex Abhi
// ==============================================================================

float safeLuma(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

float noise2D(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash12(i);
    float b = hash12(i + vec2(1.0, 0.0));
    float c = hash12(i + vec2(0.0, 1.0));
    float d = hash12(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float waterWaves(vec2 pos, float t) {
    float w1 = sin(pos.x * 1.15 + t * 1.85) * cos(pos.y * 0.90 + t * 1.40);
    float w2 = sin(pos.x * 2.10 - pos.y * 1.55 + t * 2.30) * 0.45;
    float w3 = noise2D(pos * 0.65 + vec2(t * 0.25, -t * 0.18)) * 0.65;
    return (w1 + w2 + w3) * 0.45;
}

void computeTimeFactors(vec3 worldSunDir, float rainStr, out float dayF, out float sunsetF, out float nightF) {
    float elev = clamp(worldSunDir.y, -1.0, 1.0);
    dayF = smoothstep(-0.08, 0.30, elev);
    sunsetF = exp(-pow(elev / 0.22, 2.0)) * (1.0 - rainStr * 0.65);
    nightF = 1.0 - smoothstep(-0.18, 0.10, elev);
}

vec3 computeSkyColor(vec3 viewDir, vec3 sunDir, float rainStr, float goldenMult) {
    vec3 dir = viewDir / max(length(viewDir), 1e-4);
    vec3 sDir = sunDir / max(length(sunDir), 1e-4);
    float dayF, sunsetF, nightF;
    computeTimeFactors(sDir, rainStr, dayF, sunsetF, nightF);

    float up = clamp(dir.y, 0.0, 1.0);
    float horizon = pow(1.0 - up, 3.2);

    // Rich sunlit azure zenith + warm golden horizon
    vec3 dayZenith = vec3(0.18, 0.46, 0.92);
    vec3 dayHorizon = vec3(0.66, 0.80, 0.95);

    // Cinematic golden-hour sunset
    vec3 sunZenith = vec3(0.16, 0.24, 0.52);
    vec3 sunHorizon = vec3(1.05, 0.56, 0.24) * mix(0.85, 1.20, clamp(goldenMult * 0.65, 0.0, 1.0));

    // Crisp sapphire moonlight night
    vec3 nightZenith = vec3(0.015, 0.028, 0.068);
    vec3 nightHorizon = vec3(0.045, 0.075, 0.145);

    vec3 zenith = mix(nightZenith, dayZenith, dayF);
    zenith = mix(zenith, sunZenith, sunsetF * 0.72);
    vec3 horiz = mix(nightHorizon, dayHorizon, dayF);
    horiz = mix(horiz, sunHorizon, sunsetF * 0.88);

    vec3 sky = mix(zenith, horiz, horizon);

    // Storm desaturation during rain
    float luma = safeLuma(sky);
    sky = mix(sky, vec3(luma * 0.82, luma * 0.88, luma * 0.96), rainStr * 0.68);

    // Mie forward golden sun halo & crisp solar disc
    float sunDot = max(dot(dir, sDir), 0.0);
    float sunHalo = pow(sunDot, 10.0) * 0.35 + pow(sunDot, 96.0) * 0.95;
    float sunDisc = smoothstep(0.9976, 0.9992, sunDot) * 5.2;
    vec3 sunCol = mix(vec3(1.00, 0.93, 0.78), vec3(1.05, 0.54, 0.18), sunsetF * 0.85);
    sky += sunCol * (sunHalo * (0.45 + 0.55 * goldenMult) + sunDisc) * (1.0 - rainStr * 0.85) * (1.0 - nightF * 0.85);

    // Soft cool moon halo at night
    float moonDot = max(dot(dir, -sDir), 0.0);
    float moonGlow = pow(moonDot, 22.0) * 0.16 + smoothstep(0.9980, 0.9993, moonDot) * 1.4;
    sky += vec3(0.68, 0.82, 1.00) * moonGlow * nightF * (1.0 - rainStr * 0.80);

    // Subtle twinkling stars on clear nights
    if (nightF > 0.08 && up > 0.05 && rainStr < 0.7) {
        vec2 starUv = dir.xz / (up + 0.22) * 85.0;
        vec2 sid = floor(starUv);
        float rnd = hash12(sid);
        if (rnd > 0.986) {
            vec2 sf = fract(starUv) - 0.5;
            float star = smoothstep(0.28, 0.02, length(sf));
            sky += vec3(0.85, 0.92, 1.00) * star * nightF * (1.0 - rainStr) * smoothstep(0.05, 0.35, up) * 0.9;
        }
    }

    return max(sky, vec3(0.0));
}

vec3 acesToneMap(vec3 x) {
    const float a = 2.51;
    const float b = 0.03;
    const float c = 2.43;
    const float d = 0.59;
    const float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

vec3 applyVibrance(vec3 col, float amount) {
    float l = safeLuma(col);
    float maxC = max(col.r, max(col.g, col.b));
    float minC = min(col.r, min(col.g, col.b));
    float sat = maxC - minC;
    float weight = (1.0 - clamp(sat, 0.0, 1.0)) * (amount - 1.0);
    return max(mix(vec3(l), col, 1.0 + weight), vec3(0.0));
}

// Fast 4-tap rotated shadow PCF — great soft edges on potato GPUs!
float sampleSoftShadow(sampler2D shadowTex, vec4 shadowClipPos, float bias, float shadowRes) {
    vec3 proj = shadowClipPos.xyz / max(shadowClipPos.w, 1e-4);
    proj = proj * 0.5 + 0.5;
    if (proj.x < 0.002 || proj.x > 0.998 || proj.y < 0.002 || proj.y > 0.998 || proj.z > 0.999) {
        return 1.0;
    }
    float distFade = smoothstep(0.42, 0.49, max(abs(proj.x - 0.5), abs(proj.y - 0.5)));
    float stepUv = 1.0 / max(shadowRes, 256.0);
    float lit = 0.0;
    lit += step(proj.z - bias, texture2D(shadowTex, proj.xy + vec2(-0.65, -0.35) * stepUv).r);
    lit += step(proj.z - bias, texture2D(shadowTex, proj.xy + vec2( 0.65, -0.35) * stepUv).r);
    lit += step(proj.z - bias, texture2D(shadowTex, proj.xy + vec2(-0.35,  0.65) * stepUv).r);
    lit += step(proj.z - bias, texture2D(shadowTex, proj.xy + vec2( 0.35,  0.65) * stepUv).r);
    return mix(lit * 0.25, 1.0, distFade);
}
