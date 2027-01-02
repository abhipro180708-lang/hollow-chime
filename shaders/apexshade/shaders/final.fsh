#version 120
#include "/lib/settings.glsl"

uniform sampler2D colortex0;
uniform float viewWidth;
uniform float viewHeight;

varying vec2 texCoord;

void main() {
    vec3 c = texture2D(colortex0, texCoord).rgb;
    if (SHARPEN_STRENGTH > 0.01) {
        vec2 px = vec2(1.0 / max(viewWidth, 1.0), 1.0 / max(viewHeight, 1.0));
        vec3 n = texture2D(colortex0, texCoord + vec2(0.0, px.y)).rgb;
        vec3 s = texture2D(colortex0, texCoord - vec2(0.0, px.y)).rgb;
        vec3 e = texture2D(colortex0, texCoord + vec2(px.x, 0.0)).rgb;
        vec3 w = texture2D(colortex0, texCoord - vec2(px.x, 0.0)).rgb;
        vec3 blur = (n + s + e + w) * 0.25;
        vec3 sharp = c + (c - blur) * (SHARPEN_STRENGTH * 0.65);
        c = clamp(sharp, 0.0, 1.0);
    }
    gl_FragColor = vec4(c, 1.0);
}
