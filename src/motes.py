"""Instance sun flecks, drifting petals and spray in virtual camera space."""
import moderngl as gl
import numpy as np
VERT="""#version 330
in vec4 seed;
uniform int style;
uniform vec3 timing;
out vec4 tint;
out vec2 axis;
void main(){
    float t=timing.x;
    float d=seed.z*seed.z;
    float a=seed.w*6.283185;
    vec2 p=seed.xy;
    float size=2.+5.*d;
    float opacity=1.;
    vec3 col=vec3(1.,.906,.64);
    axis=vec2(1.,0.);
    if(style==1){
        p.x=fract(p.x+t*(.059+.132*d)+.039*cos(a+t*1.97));
        p.y=fract(p.y+t*(.06+.113*d)+.035*sin(a+t*2.17));
        float angle=a+1.94*t;
        axis=vec2(cos(angle),sin(angle));
        size=(4.+24.*d)*(.78+.22*sin(3.2*t+a));
        col=mix(vec3(1.,.453,.333),vec3(1.,.952,.769),.5+.5*cos(angle*1.21));
        opacity=.28+.42*d;
    }else if(style==2){
        float f=fract(p.y+.65*t);
        p.x=p.x*1.65-.53+.63*f;
        p.y=1.-(2.84+1.9*d)*f*(1.-f);
        size=1.7+10.*d;
        col=vec3(.929,.984,1.);
        opacity=(.2+.68*d)*(.67+.33*sin(24.*t+a));
    }else{
        p.x=fract(p.x+t*.036*(.54+d)+.01*cos(a+t));
        p.y=fract(p.y-t*(.013+.027*d));
        size=1.8+7.*d;
        opacity=.38*(.21+.79*d)*(.5+.5*sin(3.1*t+2.*a));
    }
    gl_Position=vec4(p*2.-1.,0.,1.);
    gl_PointSize=size*timing.y;
    tint=vec4(col,opacity*timing.z);
}"""
FRAG="""#version 330
uniform int style;
in vec4 tint;
in vec2 axis;
out vec4 colour;
void main(){
    vec2 p=gl_PointCoord*2.-1.;
    if(style==1){
        p=mat2(axis.x,-axis.y,axis.y,axis.x)*p;
        p.y=(p.y-.25*p.x*p.x)*2.12;
    }
    float d=length(p);
    float a=1.-smoothstep(style==0?.0:.4,1.,d);
    colour=vec4(tint.rgb,tint.a*a);
}"""
class Motes:
    def __init__(self,c):
        self.ctx=c
        self.shader=c.program(vertex_shader=VERT,fragment_shader=FRAG)
        data=np.random.default_rng(791).random((2300,4),dtype='f4')
        self.buf=c.buffer(data.tobytes())
        self.mesh=c.vertex_array(self.shader,[(self.buf,'4f','seed')])

    def paint(self,k,t,s,u,alpha):
        if k in (2,10,11,13,17,19):
            mode,n=1,25
        elif k==18:
            mode,n=2,2050
        elif k in (3,4,5,6,7,8,9,12,16,20):
            mode,n=0,210
        else: return
        c=self.ctx
        self.shader['style'].value=mode
        self.shader['timing'].value=(s,c.viewport[2]/1920.,alpha*min(1.,u*9,(1.-u)*9))
        c.enable(gl.BLEND|gl.PROGRAM_POINT_SIZE)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render(gl.POINTS,vertices=n)
        c.disable(gl.BLEND|gl.PROGRAM_POINT_SIZE)
