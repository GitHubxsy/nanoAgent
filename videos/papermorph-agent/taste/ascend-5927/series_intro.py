"""Reusable two-performer opener and articulated character rig."""
from math import sin, cos, pi
from PIL import Image, ImageDraw

NIGHT="#192728"
DAY="#f4f3eb"
INK="#203031"
JADE="#89cbb8"
GOLD="#ffcf69"

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def person(d,x,y,scale,who,t,reach=0,walk=0,dark=False):
    """Foot-anchored figures facing one another. The near hand is a prop socket."""
    face=1 if who==0 else -1
    ink="#f8f4de" if dark else INK
    fill=NIGHT if dark else DAY
    accent=GOLD if who==0 else JADE
    def pt(a,b):return (x+a*scale*face,y+b*scale)
    def ln(points,c=ink,w=4):
        d.line([pt(*p) for p in points],fill=c,width=max(1,round(w*scale)),joint="curve")
    def box(a,b,c,e):
        x1,y1=pt(a,b);x2,y2=pt(c,e)
        return (min(x1,x2),y1,max(x1,x2),y2)
    def egg(a,b,c,e,f,o=ink):
        d.ellipse(box(a,b,c,e),fill=f,outline=o,width=max(1,round(3*scale)))
    stride=sin(t*10)*walk
    h=sin(t*2.5+who)*1.2-abs(stride)*5
    for k in (-1,1):
        a=k*13; foot=k*(17+stride*18)
        ln([(a,-43+h),(a+3+k*stride*8,-24),(foot,-4-max(0,k*stride)*8),(foot+10,-4-max(0,k*stride)*8)],w=5)
    ln([(-16,-85+h),(-28,-69+h),(-24,-53+h)])
    d.polygon([pt(a,b+h) for a,b in [(-17,-91),(18,-91),(25,-45),(-22,-45)]],fill=accent,outline=ink,width=max(1,round(3*scale)))
    if who==0:
        egg(-29,-148+h,30,-91+h,fill)
        ln([(-23,-135+h),(-14,-147+h),(-3,-143+h),(6,-153+h)],w=4)
        # Round glasses are the reader's silhouette, even in the chalk opener.
        egg(1,-130+h,20,-111+h,None);ln([(-17,-124+h),(1,-121+h)],w=2)
    else:
        egg(-29,-142+h,30,-89+h,fill)
        d.pieslice(box(-31,-156+h,31,-103+h),180,360,fill=accent,outline=ink,width=max(1,round(3*scale)))
        ln([(-31,-130+h),(38,-130+h)])
        ln([(-12,-75+h),(10,-75+h),(10,-60+h),(-12,-60+h),(-12,-75+h)],INK,2)
    blink=(t+who*.4)%3.7<.14
    ln([(12,-122+h),(15 if blink else 12,-122+h if blink else -119+h)],w=3)
    ln([(13,-104+h),(20,-106+h)],w=2)
    end=(24+35*reach,-58-28*reach+h)
    ln([(14,-83+h),(28+8*reach,-64-8*reach+h),end])
    egg(end[0]-4,end[1]-4,end[0]+4,end[1]+4,fill)
    return pt(*end)

def title_frame(t,episode,topic,caption,font):
    im=Image.new("RGB",(1280,720),NIGHT);d=ImageDraw.Draw(im)
    def label(x,y,v,n,c):d.text((x,y),v,font=font(n),fill=c,anchor="mm")
    label(640,95,"第 "+episode+" 期",28,GOLD)
    label(640,174,"从零开始理解 Agent",68,DAY)
    size=34
    while size>18 and d.textlength(topic,font=font(size))>1080:size-=1
    label(640,258,topic,size,JADE)
    d.line((176,548,1104,548),fill="#728682",width=3)
    approach=ease(t/.86)
    pass_=ease((t-.9)/.92)
    hold=sin(pi*ease((t-.35)/2.15))
    a=person(d,510+38*approach,548,1.40,0,t,hold,1-approach,True)
    b=person(d,768-38*approach,548,1.40,1,t,hold,1-approach,True)
    x=a[0]+(b[0]-a[0])*pass_; y=a[1]+(b[1]-a[1])*pass_-17*sin(pi*pass_)
    d.rounded_rectangle((x-18,y-28,x+18,y+1),4,fill=GOLD,outline=INK,width=2)
    d.line((x-10,y-17,x+10,y-17),fill=INK,width=2)
    label(640,627,caption,25,DAY)
    return im
