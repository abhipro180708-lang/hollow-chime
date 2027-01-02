#version 120
#include "/lib/settings.glsl"

attribute vec4 mc_Entity;
attribute vec4 mc_midTexCoord;

uniform float frameTimeCounter;
uniform mat4 shadowModelViewInverse;
uniform mat4 shadowModelView;
uniform vec3 cameraPosition;

varying vec2 texCoord;
varying vec4 vColor;

void main() {
    texCoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    vColor = gl_Color;

    vec4 viewPos = gl_ModelViewMatrix * gl_Vertex;
#if WAVING_FLORA == 1
    int id = int(mc_Entity.x + 0.5);
    if (id == 10001 || id == 10002 || id == 10003) {
        vec4 worldPos = shadowModelViewInverse * viewPos;
        vec3 wp = worldPos.xyz + cameraPosition;
        float t = frameTimeCounter * 1.6;
        float isTop = step(gl_MultiTexCoord0.y, mc_midTexCoord.y);
        float amp = (id == 10001) ? 0.045 : ((id == 10003) ? 0.095 * isTop : 0.065 * isTop);
        float swayX = sin(t + wp.x * 0.7 + wp.z * 0.5) * amp;
        float swayZ = cos(t * 0.85 + wp.z * 0.65 - wp.x * 0.4) * amp * 0.75;
        worldPos.x += swayX;
        worldPos.z += swayZ;
        viewPos = shadowModelView * worldPos;
    }
#endif
    gl_Position = gl_ProjectionMatrix * viewPos;
}
