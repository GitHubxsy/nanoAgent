"""Shared Agent title sequence, designed for the spoken series introduction."""
import math
from PIL import Image, ImageDraw

def title_frame(t, episode, topic, caption, font):
    im = Image.new("RGB", (1280, 720), "#192123")
    d = ImageDraw.Draw(im)
    ink, muted, signal = "#f6f5ec", "#b5c9c8", "#ffe69b"
    def label(x,y,text,size,color):
        d.text((x,y),text,font=font(size),fill=color,anchor="mm")
    # A pulse returns to its starting point, then holds for the title read.
    cx,cy,r = 640,192,65
    progress = min(1, max(0,t/1.28))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline="#586766",width=3)
    d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*progress,fill=signal,width=5)
    for turn in (0,1/3,2/3,progress):
        a = (turn*2-.5)*math.pi
        x,y = cx+r*math.cos(a), cy+r*math.sin(a)
        d.ellipse((x-6,y-6,x+6,y+6),fill=signal if turn<=progress else muted)
    label(cx,cy,episode,37,ink)
    label(640,340,"从零开始理解 Agent",74,ink)
    size=38
    while size>18 and d.textlength(topic,font=font(size))>1060: size-=1
    label(640,446,topic,size,muted)
    label(640,627,caption,25,ink)
    return im
