"""Render the bilingual location marks and the closing calligraphy at 4K."""
from edit import ROOT,cut
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from pathlib import Path
import os
fonts=Path(os.getenv("WINDIR","C:/Windows"))/"Fonts"
def face(path,size):
    return ImageFont.truetype(str(fonts/path),size)

def line(d,x,y,label,f,space,colour,stroke=0):
    widths=[f.getlength(c) for c in label]
    x-=.5*(sum(widths)+space*(len(widths)-1))
    for c,w in zip(label,widths):
        l,t,r,b=f.getbbox(c)
        d.text((round(x+(w-r-l)/2),round(y-(t+b)/2)),c,font=f,fill=colour,stroke_width=stroke)
        x+=w+space

def typeset(i):
    name,english=cut[i-1][1:3]
    art=Image.new("RGBA",(3840,2160))
    d=ImageDraw.Draw(art)
    if i==24:
        ink='#11455d'
        line(d,1894,634,'南昌',face('STXINGKA.TTF',535),14,ink,2)
        d.rounded_rectangle((2434,700,2521,847),radius=9,fill='#da5632')
        for j,c in enumerate('洪都'):
            line(d,2478,740+j*66,c,face('STKAITI.TTF',60),0,'#fff7de',1)
        line(d,1920,1042,'晴日漫游',face('STZHONGS.TTF',108),50,ink,1)
        d.line((1424,1042,1568,1042),fill=ink,width=4)
        d.line((2272,1042,2416,1042),fill=ink,width=4)
        line(d,1920,1206,'NANCHANG IN THE SUN',face('times.ttf',44),16,ink,1)
        blur=20
        shadow=(255,255,242,0)
    else:
        ivory='#fffef5'
        # Sun disc above an upright, widely spaced line of Song type.
        x,y=304,1770
        font=face('STZHONGS.TTF',116)
        top=y-(len(name)-1)*149
        for j,c in enumerate(name):
            line(d,x,top+j*149,c,font,0,ivory,1)
        d.ellipse((x-28,top-213,x+28,top-157),fill='#ffcc49')
        d.line((x-56,top-137,x+56,top-137),fill=ivory,width=5)
        f=face("times.ttf",43)
        w=sum(f.getlength(c) for c in english)+8*(len(english)-1)
        line(d,x-53+w/2,1918,english,f,8,ivory,1)
        blur=11
        shadow=(17,47,50,0)
    shade=Image.new('RGBA',art.size,shadow)
    box=art.getbbox()
    box=(box[0]-80,box[1]-80,box[2]+80,box[3]+80)
    a=art.crop(box).getchannel('A').filter(ImageFilter.GaussianBlur(blur))
    a=a.point(lambda v:min(255,v*2))
    blurred=Image.new('RGBA',a.size,shadow)
    blurred.putalpha(a)
    shade.paste(blurred,(box[0],box[1]+3))
    Image.alpha_composite(shade,art).save(ROOT/'type'/f'{i:02}.png',compress_level=3)
if __name__=='__main__':
    (ROOT/'type').mkdir(exist_ok=True)
    for i in (1,2,5,6,7,8,11,14,15,19,22,23,24):
        typeset(i)
