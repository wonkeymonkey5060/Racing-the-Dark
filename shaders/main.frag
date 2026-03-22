#version 330 core

uniform vec3 u_color;

out vec4 fragColor;

in vec2 f_texCoord;

uniform sampler2D sampler;

void main() {
    fragColor = texture(sampler, f_texCoord);
}