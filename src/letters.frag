#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D mask,noiseMap;
uniform vec4 control;
void main(){
    float k=control.x, u=control.y, t=control.z, opacity=control.w;
    vec2 p=uv;
    if(k<23.5){
        if(uv.x>.33||uv.y<.37) discard;
        p.y-=.022*(1.-opacity);
        float a=length((p-vec2(.083,.754))*vec2(3.7,2.35));
        float sh=(1.-smoothstep(.15,.98,a))*.36*opacity;
        vec4 m=texture(mask,p);
        float f=m.a*opacity;
        vec3 c=m.rgb*f+vec3(.014,.122,.143)*sh*(1.-f);
        float b=sh+(1.-sh)*f;
        color=vec4(c/max(.0001,b),b);
    }else{
        if(p.y>.70||p.x<.24||p.x>.76) discard;
        p=vec2(.5,.36)+(p-vec2(.5,.36))*(1.037-.048*u);
        vec4 m=texture(mask,p);
        float f=texture(noiseMap,p*.85).r;
        float reveal=smoothstep(2.33,2.77,t-(p.x-.415)*1.26+f*.14-.22*smoothstep(.415,.47,p.y));
        color=vec4(m.rgb,m.a*reveal*opacity);
    }
}
