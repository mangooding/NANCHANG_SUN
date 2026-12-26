"""Build the offline player's index and compact thumbnails from the edit."""
import json
from edit import ROOT, cut, timeline, chapters, starts
from PIL import Image
notes = [
    '纸飞机借一阵江风起飞。江对岸，两座高楼先接住了早晨的光。',
    '隔水看阁，碧瓦压着一层层朱栏。水里的那座楼，正被船过后的涟漪轻轻摇散。',
    '沿着檐角往上看，太阳恰好落在最尖的那一点。',
    '廊下的风穿过红柱子。凭栏往远处望，江上的船只有米粒那么大。',
    '拐进万寿宫的石板路，跟着一把小黄伞，去找刚开门的早点铺。',
    '趁热挑起一筷子，萝卜干、花生和辣椒油都裹在了米粉上。',
    '拌粉还剩半碗，揭开瓦罐，先喝一口莲藕汤。',
    '挑一只白糖糕带走。手指尖粘了糖，走出半条街还舍不得擦。',
    '隔着一阵白汽，做早点的阿姨笑了起来。',
    '圆圆的门洞刚好框住一座小亭，风一过，竹影在白墙上挪了几寸。',
    '百花洲的柳枝垂得低，坐在岸边，能看见石桥在水里合成一个圆。',
    '一瓣落花停在水面。三尾锦鲤从它身边游过。',
    '一朵荷花开到正盛，旁边的小花苞上歇着一只蜻蜓。',
    '走出树荫，广场忽然开阔起来。抬头看，纪念塔上红旗的轮廓映着蓝天。',
    '从桥下看过去，白色的拉索一根根铺开，像一把竖琴。',
    '车铃亮得像一面小镜子，装得下整排树和一小块蓝天。',
    '骑过一段香樟树荫，赣江又回到了右手边。',
    '细小的水珠落下来，阳光在水雾里拐了个弯。',
    '红色轿厢沿着白色轮缘缓缓升高，脚下的梢头越来越远。',
    '到高处再看一遍刚才走过的路，桥和楼阁挤进了同一扇窗。',
    '一根细线从地面伸入云里，线的另一头是只花燕子。',
    '视线越过城区，水汊把鄱阳湖边的洲滩分成了一座座绿岛。',
    '换到候鸟来访的季节。浅滩上，一只白鹤低头觅食，另一只伸长脖子望向远处。',
    '纸飞机又飞回了赣江。把眼前这片蓝天折起来，夹进今天的游记。'
]
assert len(notes)==len(cut)
previews=ROOT/'thumb'
previews.mkdir(exist_ok=True)
items=[]
for i,(name,title,en,*_) in enumerate(cut):
    img=ROOT/'art'/(name+'.png')
    with Image.open(img) as im:
        im.thumbnail((560,315),Image.Resampling.LANCZOS)
        im.convert('RGB').save(previews/f'{i+1:02}.jpg',quality=89,optimize=True)
    items.append(dict(name=title,label=en,art='art/'+img.name,at=timeline[i][1]/24,desc=notes[i]))
data={'shots':items,'chapters':list(zip(chapters,[j-1 for j in starts],[0,4,12,16,18,22]))}
(ROOT/'guide.js').write_text('const tour = '+json.dumps(data,ensure_ascii=False,indent=1)+';\n',encoding='utf8')
