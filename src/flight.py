"""A folded dart and two small flocks, in a +Z forward camera.

The camera looks down the positive Z axis. The projection maps Y down the
frame, as in the film's image plates. Each mesh is depth-tested in a small
offscreen buffer before a shutter integration pass over premultiplied RGBA.
"""
from math import cos, sin, pi
import moderngl as gl
import numpy as np


MESH = """#version 330
in vec3 position, pigment;
in vec2 fibre;
out vec3 dye;
out vec2 paper;
void main() {
    gl_Position=vec4(position,1.);
    dye=pigment;
    paper=fibre;
}"""
INK = """#version 330
in vec3 dye;
in vec2 paper;
uniform float grain;
out vec4 fragment;
float hash(vec2 p) {
    vec3 q=fract(p.xyx*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
void main() {
    // Tangled bright and dark fibres stay attached to the paper in flight.
    float pulp=hash(floor(paper*vec2(295.,621.)))+
               hash(floor(paper*vec2(749.,470.)))-1.;
    fragment=vec4(dye+grain*pulp,1.);
}"""
CARD = """#version 330
uniform vec4 box;
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*.5;
    gl_Position=vec4(2.*(box.xy+box.zw*uv)-1.,0.,1.);
}"""
SHUTTER = """#version 330
in vec2 uv;
uniform sampler2D shape;
uniform vec2 sweep, softness;
uniform float opacity;
out vec4 outputPixel;
void main(){
    // A short, slightly apodised exposure with a small circle of confusion.
    vec4 sum=vec4(0.);
    float weights=0.;
    for(int j=-6;j<=6;j++){
        float q=float(j)/6.;
        float angle=float(j)*2.39996;
        vec2 disc=vec2(cos(angle),sin(angle))*sqrt(abs(q));
        float w=1.-.52*q*q;
        sum+=texture(shape,uv+q*sweep+disc*softness)*w;
        weights+=w;
    }
    outputPixel=sum*(opacity/weights);
}"""


def unit(v):
    return v/np.linalg.norm(v)


def dart():
    """Each half runs from keel to ridge to leading edge to turned-up tip."""
    pts, colours = [], []
    for side in (-1, 1):
        nose = (.58, .0, .0)
        keel = (-.345, .144, .0)
        # Tail crease coordinates. Each pair shares the nose, like a real fold.
        folds = [
            (keel,                           (206, 85, 15)),
            ((-.360, .132, .003*side),       (255, 212, 115)),
            ((-.368, .125, .006*side),       (242, 115, 13)),
            ((-.404, .006, .034*side),       (255, 210, 83)),
            ((-.407, .000, .037*side),       (255, 252, 207)),
            ((-.412, -.002, .050*side),      (255, 247, 206)),
            ((-.420, -.007, .095*side),      (247, 146,  9)),
            ((-.429, -.010, .099*side),      (255, 205, 32)),
            ((-.497, -.059, .329*side),      (255, 200, 28)),
            ((-.498, -.060, .334*side),      (255, 245, 192)),
            ((-.503, -.065, .359*side),      (255, 161, 10)),
            ((-.492, -.104, .376*side),      (255, 119,  5)),
            ((-.489, -.109, .378*side),      (255, 236, 143)),
        ]
        for j in range(len(folds)-1):
            a, rgb = folds[j]
            b = folds[j+1][0]
            pts.append((nose, a, b))
            intensity = [1.055, .94 if j==7 else .99, 1.055]
            colours.append(np.outer(intensity, rgb)/255.)
    return np.array(pts), np.array(colours)


def curve(keys, u):
    a, b, c, d = keys
    v = 1.-u
    return v*v*v*a + 3.*u*v*(v*b+u*c) + u*u*u*d


# Projected control points (x, y, distance) and bank, in radians.
PATHS = {
    1: np.array([[-.17,.57,.88, .42],[.30,.005,1.12,-.86],
                 [.65,.52,1.86,-.40],[1.10,.11,4.17,.96]]),
    4: np.array([[.13,1.28,.67,-.16],[.51,.12,1.39,.76],
                 [.83,.21,2.38,-.21],[1.07,.22,5.73,-.53]]),
    24: np.array([[1.24,.95,.69,-.18],[.23,-.37,1.46,-.85],
                  [.28,.285,5.39,.86],[.066,.085,14.1,.06]])
}


def point(k, u):
    x,y,d,bank = curve(PATHS[k],u)
    return np.array([(x-.5)*d,(y-.5)*d*.5625,d]), bank


def aircraft(k, u, model):
    p, roll = point(k,u)
    roll += .135*sin(9.*u)+.035*sin(21.*u)
    forward = unit(point(k,u+.001)[0]-point(k,u-.001)[0])
    side = unit(np.cross(forward, [0.,1.,0.]))
    down = np.cross(side,forward)
    right = side*cos(roll)+down*sin(roll)
    belly = down*cos(roll)-side*sin(roll)
    inclination = .075
    axis = np.array([forward*cos(inclination)-belly*sin(inclination),
                     belly*cos(inclination)+forward*sin(inclination),right])
    vertices, dye = model
    xyz = p + .298*(vertices@axis)
    # Face normals for two-sided diffuse reflection and transmitted sunlight.
    n = np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    n /= np.linalg.norm(n,axis=1)[:,None]
    n[np.sum(n*xyz.mean(1),axis=1)>0] *= -1.
    light = unit(np.array([.53,-.83,-.37]))
    lambert = np.maximum(0.,n@light)
    shine = np.maximum(0.,n@unit(light-unit(p)))**18
    brightness = (.82-.12*n[:,1]+.175*lambert)[:,None,None]
    colour = brightness*dye + .12*shine[:,None,None]
    haze = min(.60,max(0.,p[2]-2.)*.054)
    colour = colour*(1.-haze)+haze*np.array([.83,.91,.98])
    return xyz, colour, vertices[:,:,(0,2)]


def bird(phase, white):
    """Body cross sections, jointed wings, seven separated primary feathers."""
    pts, colors = [], []
    body = (.97,.96,.89) if white else (.19,.265,.32)
    tip = (.14,.19,.24)
    def strip(rows, palette):
        for (a,b),(c,d),col in zip(rows,rows[1:],palette):
            pts.extend([(a,b,c),(c,b,d)])
            colors.extend([col,col])
    # The narrow dark legs, white body and crown, contrasting bill.
    parts = [(-.67,.048,.004),(-.38,.036,.008),(-.24,.021,.019),
             (-.10,.008,.057),(.019,0.,.072),(.14,-.009,.035),
             (.23,-.020,.016),(.414,-.023,.012),(.46,-.032,.029),
             (.51,-.032,.018),(.639,-.026,.002)]
    strip([((x,y-h,0.),(x,y+h,0.)) for x,y,h in parts],
          [tip,tip]+[body]*7+[tip])
    for s in (-1,1):
        # Wrist lag and the flexible tips give a different profile on recovery.
        a = .22+.75*sin(phase)
        b = a-.23-.62*cos(phase-.22)
        def section(x,r):
            m,n = min(.336,r),max(0.,r-.336)
            return (x-.035*r*cos(phase),
                    -.023-sin(a)*m-sin(b)*n,
                    s*(cos(a)*m+cos(b)*n))
        edges = [(0.,-.14,.12),(.23,-.17,.143),(.336,-.12,.19),
                 (.50,-.127,.154),(.583,-.085,.097),(.66,-.041,.026)]
        rows = [(section(x,r),section(y,r)) for r,x,y in edges]
        shade = np.array(body)*(.88+.11*s*(1. if white else .5))
        strip(rows,[shade,shade,shade,tip,tip])
        for j in range(7):
            x = -.129+.037*j
            pts.append((section(x,.506),section(x+.039,.506),
                        section(x-.077+.009*j,.64+.089*sin(.49*j))))
            colors.append(tip)
    return np.array(pts), np.array(colors)


def flock(k, t):
    white = k==22
    xyz, colours = [], []
    # Loose echelon with staggered wingbeats and small, independent climbs.
    for i,(dx,dy,s) in enumerate([(0.,0.,1.),(-.048,-.024,.81),(-.089,-.044,.77),
                                 (-.056,.037,.87),(-.122,.062,.73),(-.177,.067,.65),
                                 (-.225,.091,.71)]):
        if white:
            x=.32+1.61*dx+.213*t
            y=.245+1.28*dy+.018*t
            size=.049*s
            bearing=.79
        else:
            x=.356-dx-.108*t
            y=.232+dy-.015*t
            size=.026*s
            bearing=pi-.73
        phase=t*(7.34+.50*sin(i*4.))+i*2.13
        y+=.006*sin(2.*t+3.*i)-.004*cos(phase)
        vertices, pigment = bird(phase, white)
        a,b = sin(bearing),cos(bearing)
        # An oblique view separates front and back wings.
        axis = np.array([[b, .018,a],[0.,1.,0.],[-a,.157,b]])
        z = 1./s
        xyz.append((np.array([x-.5,(y-.5)*.5625,1.])+size*vertices@axis)*z)
        colours.append(np.repeat(pigment[:,None,:],3,axis=1))
    vertices = np.concatenate(xyz)
    return vertices, np.concatenate(colours), np.zeros_like(vertices[:,:,:2])


class Flight:
    def __init__(self,ctx):
        self.ctx = ctx
        self.model = dart()
        self.mesh = ctx.program(vertex_shader=MESH,fragment_shader=INK)
        self.data = ctx.buffer(reserve=256*1024,dynamic=True)
        self.va = ctx.vertex_array(self.mesh,[(self.data,'3f 3f 2f','position','pigment','fibre')])
        self.lens = ctx.program(vertex_shader=CARD,fragment_shader=SHUTTER)
        self.card = ctx.vertex_array(self.lens,[])
        self.layer = ctx.texture((1280,1280),4)
        self.layer.repeat_x = self.layer.repeat_y = False
        self.target = ctx.framebuffer([self.layer],ctx.depth_renderbuffer(self.layer.size))
        self.lens['shape'].value = 4

    def paint(self,k,t,u,alpha):
        if k not in (1,2,4,22,24) or alpha<=0.:
            return
        plane = k in PATHS
        if plane:
            xyz,dye,uv = aircraft(k,u,self.model)
            du = .001
            duration = {1:3.5,4:2.5,24:5.5}[k]
            drift = (curve(PATHS[k],u+du)-curve(PATHS[k],u-du))[:2]/(2.*du*duration)
            defocus = max(0.,1.-xyz[:,:,2].mean())*.0045
            if k==24:
                alpha *= min(1.,max(0.,(1.-u)*4.))
        else:
            xyz,dye,uv = flock(k,t)
            drift = np.array([.213,.018] if k==22 else [-.108,-.015])
            defocus = .00015
        # Perspective and a tight padded rectangle for this exposure.
        xy = xyz[:,:,:2]/xyz[:,:,2:]*[1.,16./9.]+.5
        lo = xy.min((0,1))-.018
        hi = xy.max((0,1))+.018
        if (lo>1.).any() or (hi<0.).any():
            return
        span = hi-lo
        xyz[:,:,:2] = 2.*(xy-lo)/span-1.
        z = xyz[:,:,2]
        z[:] = 1.8*(z-z.min())/max(.001,z.max()-z.min())-.9
        packed = np.concatenate([xyz,dye,uv],axis=2).astype('f4')
        c = self.ctx
        dest,viewport = c.fbo,c.viewport
        self.target.use()
        self.target.clear()
        c.enable(gl.DEPTH_TEST)
        self.data.write(packed.tobytes())
        self.mesh['grain'].value = .043 if plane else 0.
        self.va.render(gl.TRIANGLES,vertices=len(xyz)*3)
        c.disable(gl.DEPTH_TEST)
        dest.use()
        c.viewport = viewport
        self.layer.build_mipmaps()
        self.layer.use(4)
        self.lens['box'].value = (*lo,*span)
        self.lens['opacity'].value = alpha
        self.lens['sweep'].value = tuple(drift*(.0068 if plane else .0045)/span)
        radius = (.51/viewport[2]+defocus)
        self.lens['softness'].value = tuple(radius*np.array([1.,16./9.])/span)
        c.enable(gl.BLEND)
        c.blend_func = gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.card.render(gl.TRIANGLE_STRIP,vertices=4)
        c.blend_func = gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        c.disable(gl.BLEND)
