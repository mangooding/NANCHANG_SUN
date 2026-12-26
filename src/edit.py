"""A summer's day in Nanchang. Each beat = twelve film frames."""
import math
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'.lib'))
FPS = 24
BEAT = 12
# plate / Chinese / English / beats / camera movement (x, y, magnification, roll)
cut = [
 ('river','赣江','GAN RIVER',7, (.44,.55,1.21,-1),(.50,.497,1.03,0)),
 ('teng','滕王阁','TENGWANG PAVILION',9,(.498,.498,1.018,0),(.564,.445,1.162,0)),
 ('roof','飞檐','UPTURNED EAVES',3,(.44,.535,1.30,2.6),(.52,.486,1.078,0)),
 ('porch','凭栏','ABOVE THE RIVER',5,(.466,.50,1.115,-1),(.608,.515,1.345,0)),
 ('street','万寿宫','WANSHOUGONG',7,(.50,.50,1.02,0),(.523,.538,1.235,.35)),
 ('noodle','南昌拌粉','RICE NOODLES',4,(.50,.578,1.25,-1.1),(.529,.47,1.136,0)),
 ('soup','瓦罐汤','CLAY POT SOUP',3,(.5,.5,1.06,-2),(.567,.445,1.354,3)),
 ('market','白糖糕','SUGAR RICE CAKES',4,(.548,.532,1.19,2.5),(.49,.50,1.045,0)),
 ('smile','早安','GOOD MORNING',6,(.53,.47,1.183,0),(.498,.502,1.036,-.45)),
 ('garden','月洞门','MOON GATE',6,(.5,.5,1.02,0),(.494,.505,1.43,0)),
 ('pond','百花洲','BAIHUAZHOU',7,(.559,.53,1.22,0),(.495,.5,1.025,0)),
 ('koi','游鱼','KOI',4,(.49,.475,1.118,-2),(.543,.549,1.29,4.5)),
 ('lotus','荷风','LOTUS BREEZE',7,(.49,.51,1.04,0),(.563,.472,1.24,-.7)),
 ('plaza','八一广场','BAYI SQUARE',6,(.555,.443,1.153,-.54),(.498,.498,1.009,0)),
 ('bridge','八一大桥','BAYI BRIDGE',6,(.42,.466,1.29,-3.3),(.541,.515,1.162,1.25)),
 ('bike','车铃','BICYCLE BELL',4,(.464,.523,1.132,-1.8),(.57,.472,1.29,1.5)),
 ('path','沿江骑行','RIVERSIDE RIDE',4,(.50,.5,1.035,0),(.50,.526,1.32,-.64)),
 ('fountain','水花','SPRAY',4,(.558,.544,1.26,2),(.482,.484,1.08,-.8)),
 ('wheel','南昌之星','STAR OF NANCHANG',9,(.553,.442,1.296,-2.1),(.499,.498,1.008,0)),
 ('cabin','云端','ABOVE THE CITY',7,(.433,.47,1.212,.3),(.524,.493,1.107,0)),
 ('kite','纸鸢','SWALLOW KITE',8,(.529,.495,1.21,-3.1),(.5,.498,1.012,0)),
 ('wetland','南矶湿地','NANJI WETLANDS',6,(.51,.562,1.228,-2.1),(.502,.49,1.054,0)),
 ('cranes','白鹤','SIBERIAN CRANES',7,(.495,.495,1.017,0),(.563,.433,1.167,0)),
 ('sky','南昌·晴日漫游','NANCHANG',11,(.508,.579,1.232,0),(.50,.498,1.018,0)),
]
chapters = ['江上初晴','老街过早','湖心听风','沿江骑行','去乘摩天轮','白鹤归处']
starts = [1,5,10,14,19,22]
timeline = []
total = 0
for k, (_,name,_,beats,*_) in enumerate(cut,1):
    timeline.append((k,total,beats*BEAT,name))
    total += beats*BEAT
assert total == 72*FPS
assert [timeline[i-1][1] for i in starts] == [n*12*FPS for n in range(6)]

def pose(k,x):
    *_, a,b = cut[k-1]
    if k in (1,8,11,14,19,22,24):
        t = .29*x+.71*(1-(1-x)**2.32)
    elif k in (3,4,10,15,17,21):
        t = .62*x+.38*x*x*x
    else:
        t = .46*x+.54*x*x*(3-2*x)
    px,py,_,r = [m+(n-m)*t for m,n in zip(a,b)]
    return px,py,a[2]*(b[2]/a[2])**t,math.radians(r)
