#version 120
#include "/lib/settings.glsl"

attribute vec4 mc_Entity;
attribute vec4 mc_midTexCoord;

uniform float frameTimeCounter;
uniform mat4 gbufferModelViewInverse;
uniform mat4 gbufferModelView;
uniform mat4 shadowModelView;
uniform mat4 shadowProjection;
uniform vec3 cameraPosition;

varying vec2 texCoord;
varying vec2 lmCoord;
varying vec4 vColor;
varying vec3 vNormal;
varying vec3 vWorldPos;
varying vec4 vShadowPos;
varying float vIsEmissive;
varying float vIsFoliage;

void main() {
    texCoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    lmCoord = (gl_TextureMatrix[1] * gl_MultiTexCoord1).xy;
    vColor = gl_Color;
    vNormal = gl_NormalMatrix * gl_Normal;

    int id = int(mc_Entity.x + 0.5);
    vIsEmissive = (id == 10005) ? 1.0 : 0.0;
    vIsFoliage = (id == 10001 || id == 10002 || id == 10003) ? 1.0 : 0.0;

    vec4 viewPos = gl_ModelViewMatrix * gl_Vertex;
    vec4 worldPos = gbufferModelViewInverse * viewPos;

#if WAVING_FLORA == 1
    if (vIsFoliage > 0.5) {
        vec3 wp = worldPos.xyz + cameraPosition;
        float t = frameTimeCounter * 1.6;
        float isTop = step(gl_MultiTexCoord0.y, mc_midTexCoord.y);
        float amp = (id == 10001) ? 0.045 : ((id == 10003) ? 0.095 * isTop : 0.065 * isTop);
        worldPos.x += sin(t + wp.x * 0.70 + wp.z * 0.50) * amp;
        worldPos.z += cos(t * 0.85 + wp.z * 0.65 - wp.x * 0.40) * amp * 0.75;
        viewPos = gbufferModelView * worldPos;
    }
#endif

    vWorldPos = worldPos.xyz;
    vShadowPos = shadowProjection * (shadowModelView * worldPos);
    gl_Position = gl_ProjectionMatrix * viewPos;
}
