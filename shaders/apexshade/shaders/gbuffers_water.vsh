#version 120
#include "/lib/settings.glsl"

attribute vec4 mc_Entity;

uniform float frameTimeCounter;
uniform mat4 gbufferModelViewInverse;
uniform mat4 gbufferModelView;
uniform vec3 cameraPosition;

varying vec2 texCoord;
varying vec2 lmCoord;
varying vec4 vColor;
varying vec3 vNormal;
varying vec3 vWorldPos;
varying vec3 vViewPos;
varying float vIsWater;

void main() {
    texCoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    lmCoord = (gl_TextureMatrix[1] * gl_MultiTexCoord1).xy;
    vColor = gl_Color;
    vNormal = gl_NormalMatrix * gl_Normal;

    int id = int(mc_Entity.x + 0.5);
    vIsWater = (id == 10004) ? 1.0 : 0.0;

    vec4 viewPos = gl_ModelViewMatrix * gl_Vertex;
    vec4 worldPos = gbufferModelViewInverse * viewPos;

#if WAVING_WATER == 1
    if (vIsWater > 0.5) {
        vec3 wp = worldPos.xyz + cameraPosition;
        float wave = sin(wp.x * 1.15 + frameTimeCounter * 2.0) * cos(wp.z * 0.95 + frameTimeCounter * 1.5);
        worldPos.y += wave * 0.045 - 0.025;
        viewPos = gbufferModelView * worldPos;
    }
#endif

    vWorldPos = worldPos.xyz;
    vViewPos = viewPos.xyz;
    gl_Position = gl_ProjectionMatrix * viewPos;
}
