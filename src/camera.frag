#version 330
// Lens path, reflected sunlight, atmosphere and transitions. Spatial coordinates
// are expressed on the individual 16:9 negative before camera projection.
in vec2 uv;
out vec4 color;
uniform vec4 clock,cam,future;
uniform sampler2D sheet,after,noiseMap;
uniform int k;
const vec2 aspect=vec2(1.77777778,1.);
const vec3 sun=vec3(1.,.804,.45);
#define t clock.y
#define u clock.x
#define S smoothstep
mat2 turn(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float bell(float x,float width){x/=width;return exp2(-x*x);}
float fog(vec2 p){return texture(noiseMap,p).r;}
float hot(vec2 q){return texture(noiseMap,q).g-.5;}
vec2 position(vec2 r,vec4 cam0){return cam0.xy+(turn(cam0.w)*r)/aspect/cam0.z;}
float light(vec3 p){return dot(p,vec3(.2126,.7152,.0722));}
// The frequency of the reflected ripples increases with distance.
vec3 water(vec2 q,vec3 c,float level,float gate){
    float a=S(level,level+.055,q.y)*gate;
    if(a<.001) return c;
    float depth=.21+max(.0,q.y-level);
    vec2 p=vec2((q.x-.5)/depth*.77,1./depth*.74);
    float h=hot(p+vec2(.035,.057)*t)+hot(p*1.36-vec2(.021,.084)*t)*.62;
    float w=hot(p*vec2(.52,1.2)+vec2(.03,-.055)*t);
    vec2 slope=vec2(.0071*w,.011*h)*depth;
    vec3 r=texture(sheet,q+slope).rgb;
    float glint=S(.345,.68,h+.37*w)*S(.36,.95,light(c))*.58;
    return mix(c,mix(c,r,.73)+glint*vec3(1.,.978,.866)+vec3(.033,.051,.063)*h,a);
}
vec3 steam(vec2 q,vec3 c,vec2 origin,float width){
    vec2 v=q-origin;
    float distanceY=max(0.,-v.y);
    float envelope=S(-.09,.055,-v.y)*bell(distanceY,.47);
    v.x+=.045*sin(8.*v.y+t*2.)*distanceY-.082*distanceY;
    vec2 r=v*vec2(2.5,.71)+vec2(-.05,.178)*t;
    float n=fog(r);
    float f=fog(r*1.82+vec2(.25*n,.06*t));
    float steam=bell(v.x+.082*(n-.5),width+distanceY*.13)*envelope;
    return mix(c,vec3(1.,.963,.871),steam*S(.28,.83,n*.46+.54*f)*.49);
}
vec3 halo(vec2 r,vec2 src){
    vec2 p=src-r;
    float flare=bell(p.y,.004)*bell(p.x,.34)*.22+bell(length(p),.085)*.66;
    float ring=bell(length(r+.52*src)-.062,.013);
    vec3 ghost=vec3(.085,.183,.162)*(.28*ring+.35*bell(length(r+.76*src),.077));
    return sun*(flare+.27*bell(length(p),.32))+ghost;
}
void main(){
    vec2 v=(uv-.5)*aspect;
    vec2 q=position(v,cam);
    vec3 c=texture(sheet,q).rgb;
    if(k==1) c=water(q,c,.617,1.);
    if(k==2) c=water(q,c,.721,S(.13,.34,q.x)+.0);
    if(k==4) c=water(q,c,.523,S(.50,.81,q.x)*(1.-S(.55,.61,q.y)));
    if(k==11) c=water(q,c,.641,1.);
    if(k==15) c=water(q,c,.892,1.);
    if(k==23) c=water(q,c,.798,1.);
    if(k==12){
        vec2 r=(q-vec2(.307,.407))*aspect;
        float d=length(r);
        float a=sin(d*169.-t*12.)*bell(d-.152*t-.035,.085);
        float b=hot(q*.69+vec2(-.048,.08)*t);
        c=mix(c,texture(sheet,q+vec2(.001,.004)*b+.003*a*normalize(r)/aspect).rgb,.78);
        c+=sun*(.074*max(a,0.)+.08*S(.305,.52,b));
    }
    if(k==6||k==7||k==9||k==3){
        // Warm the darker, interior exposures and lift the fill light.
        c=1.-(1.-c)*(1.-vec3(.32,.333,.29)*c);
        c+=vec3(.035,.053,.058)*(1.-c);
    }
    if(k==6)c=steam(q,c,vec2(.449,.727),.208);
    if(k==7)c=steam(q,c,vec2(.517,.462),.105);
    if(k==9)c=steam(q,c,vec2(.767,.874),.109);
    if(k==18){
        float lightJet=S(.61,.92,light(c))*S(.35,.8,c.b);
        float a=hot(q*1.36+vec2(-.247,.15-q.x*.32)*t);
        c=mix(c,texture(sheet,q+vec2(.017,-.009)*a).rgb,.45*lightJet);
        c+=vec3(.36)*lightJet*a;
    }
    if(k==5||k==10||k==11||k==13||k==16||k==17){
        // Dappled shadows travel across sunlit walls and along the cycle path.
        float i=fog(q*.34+vec2(.015,.013)*t);
        float d=fog(q*.68+vec2(.025,.014)*t);
        c*=1.+.11*(S(.21,.78,i*.68+d*.32)-.5);
    }
    if(k==3 || k==16 || k==20) {
        vec2 src=k==3?vec2(.799,.377):(k==16?vec2(.633,.554):vec2(.14,.03));
        vec2 r=(turn(-cam.w)*((src-cam.xy)*aspect))*cam.z;
        c+=halo(v,r)*(.13+.36*bell(t-(k==16?.46:.79),.34));
    }
    if(k==1||k==2||k==4||k==13||k==15||k==19||k==21||k==22||k==24){
        // An optical veil skims the sunlit edge of the image.
        float x=dot(uv,vec2(1.,.32))-(.67+.31*u);
        c+=sun*(.027*bell(x,.09)+.018*bell(x,.21))*(1.-.75*uv.y);
    }
    c+=vec3(.011,.007,.004);
    c*=1.-.048*dot(v,v);
    // Hand-picked overlaps; the short breakfast and cycling inserts stay on the beat.
    if(k==4 || k==10 || k==13 || k==18 || k==21 || k==23){
        float z=S(k==23?.79:.856,1.,u);
        if(z>.0001){
            float mist=fog(q*.55+vec2(.035*t,.0))-.5;
            vec3 n=texture(after,position(v,future)).rgb;
            float sweep=uv.x*.49-uv.y*.09+mist*.19;
            float mixIn=S(.0,1.,z+(z-.5+sweep-.2)*z*(1.-z)*2.);
            float glow=4.*z*(1.-z);
            if(k==10){
                float r=length(v-vec2(.066,.05));
                mixIn=1.-S(z*1.66-.52,z*1.66+.02,r);
            }
            c=mix(c,n,mixIn)+vec3(1.,.917,.739)*glow*(k==18?.28:.134);
        }
    }
    if(k==1)c=mix(vec3(1.,.992,.935),c,clock.w);
    // Lift the middle of the sky to give the calligraphy a luminous ground.
    if(k==24){
        float cloud=bell(v.x,.53)*bell(v.y+.15,.335)*S(.6,1.9,t);
        c=mix(c,vec3(.996,.994,.946),cloud*.68);
    }
    color=vec4(c,1.);
}
